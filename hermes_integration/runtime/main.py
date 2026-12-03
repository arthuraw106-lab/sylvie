"""Hermes Runtime Adapter - Wraps Hermes Agent for Sylvie"""

from contextlib import asynccontextmanager

import httpx
import structlog
from fastapi import FastAPI
from shared.config import settings

logger = structlog.get_logger()


class HermesRuntime:
    """Thin adapter over Hermes Agent API."""

    def __init__(self):
        self.base_url = settings.HERMES_BASE_URL
        self.api_key = settings.HERMES_API_KEY
        self.client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"} if self.api_key else {},
            timeout=30.0,
        )
        return self

    async def __aexit__(self, *args):
        if self.client:
            await self.client.aclose()

    async def health(self) -> dict:
        """Check Hermes health."""
        resp = await self.client.get("/health")
        return resp.json()

    async def create_session(self, profile: str = "secops") -> dict:
        """Create new Hermes session."""
        resp = await self.client.post("/sessions", json={"profile": profile})
        return resp.json()

    async def send_message(self, session_id: str, message: str, tools: list = None) -> dict:
        """Send message to Hermes session."""
        payload = {"message": message}
        if tools:
            payload["tools"] = tools
        resp = await self.client.post(f"/sessions/{session_id}/messages", json=payload)
        return resp.json()

    async def get_session(self, session_id: str) -> dict:
        """Get session state."""
        resp = await self.client.get(f"/sessions/{session_id}")
        return resp.json()

    async def delete_session(self, session_id: str) -> dict:
        """Delete session."""
        resp = await self.client.delete(f"/sessions/{session_id}")
        return resp.json()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("hermes_integration_started", version=settings.VERSION)
    yield
    logger.info("hermes_integration_stopped")


app = FastAPI(
    title="Sylvie - Hermes Integration", version=settings.VERSION, lifespan=lifespan,
)


@app.get("/health")
async def health():
    async with HermesRuntime() as runtime:
        return await runtime.health()


@app.post("/v1/sessions")
async def create_session(request: dict):
    """Create Hermes session with secops profile."""
    profile = request.get("profile", "secops")
    async with HermesRuntime() as runtime:
        return await runtime.create_session(profile)


@app.post("/v1/sessions/{session_id}/message")
async def send_message(session_id: str, request: dict):
    """Send message to Hermes session."""
    message = request.get("message")
    tools = request.get("tools")
    async with HermesRuntime() as runtime:
        return await runtime.send_message(session_id, message, tools)


@app.get("/v1/sessions/{session_id}")
async def get_session(session_id: str):
    """Get Hermes session state."""
    async with HermesRuntime() as runtime:
        return await runtime.get_session(session_id)


@app.delete("/v1/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete Hermes session."""
    async with HermesRuntime() as runtime:
        return await runtime.delete_session(session_id)
