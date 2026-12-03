"""API Gateway - AuthN, RBAC, Rate Limiting"""

from contextlib import asynccontextmanager
from pathlib import Path
from pydantic import BaseModel

import structlog
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from shared.auth import create_access_token, get_current_user, get_password_hash, verify_password
from shared.config import settings
from shared.database import close_db, get_session, init_db
from shared.models import User
from shared.rate_limit import rate_limiter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = structlog.get_logger()


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    logger.info("gateway_started", version=settings.VERSION)
    yield
    await close_db()
    logger.info("gateway_stopped")


app = FastAPI(title="Sylvie - API Gateway", version=settings.VERSION, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for docs
static_dir = Path(__file__).parent / "sylvie-docs-fa.html"
if static_dir.exists():
    app.mount("/docs", StaticFiles(directory=static_dir.parent, html=True), name="docs")

app.middleware("http")(rate_limiter)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "gateway"}


@app.post("/api/v1/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest, session: AsyncSession = Depends(get_session)):
    # Dev login: find user by email, accept any password
    # TODO: Add password_hash column to User model and verify properly
    result = await session.execute(select(User).where(User.email == request.email))
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create access token
    access_token = create_access_token(
        data={
            "user_id": str(user.id),
            "org_id": str(user.org_id),
            "email": user.email,
            "role": user.role.value,
        }
    )
    
    return LoginResponse(
        access_token=access_token,
        user={
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "org_id": str(user.org_id),
        }
    )


@app.get("/v1/me")
async def get_current_user_info(user=Depends(get_current_user)):
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "org_id": str(user.org_id),
    }


# Include routers
from services.gateway.api import conversations, engagements, scope_snapshots, proxy

app.include_router(conversations.router, prefix="/v1/conversations", tags=["conversations"])
app.include_router(engagements.router, prefix="/v1", tags=["engagements"])
app.include_router(scope_snapshots.router, prefix="/v1", tags=["scope-snapshots"])
app.include_router(proxy.router, tags=["proxy"])


# Serve React frontend (production build)
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/assets", StaticFiles(directory=static_dir / "assets"), name="assets")
    
    @app.get("/{full_path:path}")
    @app.head("/{full_path:path}")
    async def serve_spa(full_path: str):
        # Don't intercept API routes
        if full_path.startswith("v1/") or full_path.startswith("health") or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        # Serve index.html for all other routes (SPA routing)
        index_file = static_dir / "index.html"
        if index_file.exists():
            from fastapi.responses import FileResponse
            return FileResponse(index_file)
        raise HTTPException(status_code=404, detail="Frontend not built")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code, content={"error": exc.detail, "code": exc.status_code},
    )
