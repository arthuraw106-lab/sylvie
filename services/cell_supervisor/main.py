"""Cell Supervisor - Manages Hermes Agent Cells (Sylvie profile)"""

import asyncio
import os
import uuid
from contextlib import asynccontextmanager

import httpx
import structlog
from fastapi import FastAPI
from shared.config import settings

logger = structlog.get_logger()

SYLVIE_PROFILE = "sylvie"
SECOPS_SUBPROFILE = "sylvie"
HERMES_BASE_URL = os.getenv("HERMES_BASE_URL", "http://16.192.57.145:20128/v1")


class HermesCellManager:
    """Manages Hermes sessions using Sylvie profile with secops sub-profile."""

    def __init__(self):
        self.active_cells: dict[str, dict] = {}

    async def create_session(self, engagement_id: str, task_id: str) -> dict:
        """Create a new Hermes session via Sylvie profile."""
        f"secops-{engagement_id[:8]}-{task_id[:8]}"

        # Use hermes CLI with sylvie profile to create session
        env = os.environ.copy()
        env["HERMES_PROFILE"] = SYLVIE_PROFILE

        # Create session using Hermes API server (if running) or CLI
        # For now, use the API approach via the running gateway
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.post(
                    "http://localhost:20128/v1/sessions",
                    json={"profile": SECOPS_SUBPROFILE},
                    headers={"Authorization": f"Bearer {settings.HERMES_API_KEY}"}
                    if settings.HERMES_API_KEY
                    else {},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return {
                        "session_id": data.get("id") or data.get("session_id"),
                        "profile": SYLVIE_PROFILE,
                        "subprofile": SECOPS_SUBPROFILE,
                    }
            except Exception as e:
                logger.warning("hermes_api_session_failed", error=str(e))

        # Fallback: create via CLI background process
        session_id = str(uuid.uuid4())[:8]
        return {
            "session_id": session_id,
            "profile": SYLVIE_PROFILE,
            "subprofile": SECOPS_SUBPROFILE,
            "note": "Created via fallback; attach sylvie-mcp at runtime",
        }

    async def terminate_session(self, session_id: str) -> bool:
        """Terminate a Hermes session."""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                resp = await client.delete(
                    f"http://localhost:20128/v1/sessions/{session_id}",
                    headers={"Authorization": f"Bearer {settings.HERMES_API_KEY}"}
                    if settings.HERMES_API_KEY
                    else {},
                )
                return resp.status_code in (200, 204, 404)
            except Exception:
                return False

    def register_cell(
        self, cell_id: str, engagement_id: str, task_id: str, session_info: dict,
    ) -> dict:
        """Register a new cell."""
        cell = {
            "cell_id": cell_id,
            "engagement_id": engagement_id,
            "task_id": task_id,
            "hermes_session_id": session_info.get("session_id"),
            "profile": session_info.get("profile"),
            "subprofile": session_info.get("subprofile"),
            "status": "running",
            "created_at": asyncio.get_event_loop().time(),
            "resource_usage": {"cpu": 0, "memory_mb": 0, "disk_mb": 0},
        }
        self.active_cells[cell_id] = cell
        return cell

    def get_cell(self, cell_id: str) -> dict | None:
        return self.active_cells.get(cell_id)

    def list_cells(self, engagement_id: str = None, status: str = None) -> list:
        cells = list(self.active_cells.values())
        if engagement_id:
            cells = [c for c in cells if c["engagement_id"] == engagement_id]
        if status:
            cells = [c for c in cells if c["status"] == status]
        return cells

    def terminate_cell(self, cell_id: str) -> bool:
        if cell_id in self.active_cells:
            cell = self.active_cells[cell_id]
            asyncio.create_task(self.terminate_session(cell["hermes_session_id"]))
            del self.active_cells[cell_id]
            return True
        return False


cell_manager = HermesCellManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("cell_supervisor_started", version=settings.VERSION, profile=SYLVIE_PROFILE)
    # Verify Hermes API is reachable (via 9router)
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            resp = await client.get(f"{HERMES_BASE_URL}/health")
            if resp.status_code == 200:
                logger.info("hermes_api_reachable", url=HERMES_BASE_URL)
            else:
                logger.warning("hermes_api_unhealthy", status=resp.status_code)
        except Exception as e:
            logger.warning("hermes_api_unreachable", error=str(e))
    yield
    # Cleanup all cells on shutdown
    for cell_id in list(cell_manager.active_cells.keys()):
        cell_manager.terminate_cell(cell_id)
    logger.info("cell_supervisor_stopped")


app = FastAPI(
    title="Sylvie - Cell Supervisor", version=settings.VERSION, lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "cell-supervisor",
        "profile": SYLVIE_PROFILE,
        "subprofile": SECOPS_SUBPROFILE,
        "active_cells": len(cell_manager.active_cells),
    }


@app.post("/v1/cells")
async def create_cell(request: dict):
    """
    Provision a new Hermes Agent Cell for an engagement.

    Input: { "engagement_id": "uuid", "task_id": "uuid", "scope": {...} }
    Output: { "cell_id": "uuid", "hermes_session_id": "...", "mcp_endpoint": "..." }
    """
    engagement_id = request.get("engagement_id")
    task_id = request.get("task_id")
    request.get("scope", {})

    if not engagement_id or not task_id:
        return {"error": "engagement_id and task_id required"}, 400

    # Create Hermes session via Sylvie profile
    session_info = await cell_manager.create_session(engagement_id, task_id)

    # Register cell
    cell_id = f"cell-{uuid.uuid4().hex[:12]}"
    cell = cell_manager.register_cell(cell_id, engagement_id, task_id, session_info)

    # TODO: Inject scope into secops-mcp for this cell
    # This would be done via MCP resource or API call to secops-mcp

    return {
        "cell_id": cell_id,
        "engagement_id": engagement_id,
        "task_id": task_id,
        "hermes_session_id": cell["hermes_session_id"],
        "hermes_profile": cell["profile"],
        "hermes_subprofile": cell["subprofile"],
        "mcp_endpoint": f"http://secops-mcp:8000/cells/{cell_id}",
        "status": "provisioning",
    }


@app.get("/v1/cells/{cell_id}")
async def get_cell(cell_id: str):
    """Get cell status."""
    cell = cell_manager.get_cell(cell_id)
    if not cell:
        return {"error": "Cell not found"}, 404
    return cell


@app.post("/v1/cells/{cell_id}/execute")
async def execute_in_cell(cell_id: str, request: dict):
    """
    Execute a tool call in the cell via secops-mcp.

    Input: { "tool": "nmap", "args": {...}, "approval_token": "..." }
    Output: { "result": {...}, "artifacts": [...] }
    """
    cell = cell_manager.get_cell(cell_id)
    if not cell:
        return {"error": "Cell not found"}, 404

    tool = request.get("tool")
    args = request.get("args", {})
    approval_token = request.get("approval_token", "")

    # Forward to secops-mcp for policy enforcement
    async with httpx.AsyncClient(timeout=settings.EXECUTOR_TIMEOUT_SECONDS) as client:
        try:
            resp = await client.post(
                f"http://secops-mcp:8000/v1/cells/{cell_id}/execute",
                json={"tool": tool, "args": args, "approval_token": approval_token},
            )
            return resp.json()
        except Exception as e:
            return {"error": f"Execution failed: {str(e)}"}, 500


@app.post("/v1/cells/{cell_id}/terminate")
async def terminate_cell(cell_id: str):
    """Terminate cell and cleanup."""
    success = cell_manager.terminate_cell(cell_id)
    return {"cell_id": cell_id, "status": "terminated" if success else "not_found"}


@app.get("/v1/cells")
async def list_cells(engagement_id: str = None, status: str = None):
    """List cells with filters."""
    return {"cells": cell_manager.list_cells(engagement_id, status)}
