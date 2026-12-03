"""Orchestrator Service - Workflow Engine"""

from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from shared.config import settings

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("orchestrator_started", version=settings.VERSION)
    yield
    logger.info("orchestrator_stopped")


app = FastAPI(title="Sylvie - Orchestrator", version=settings.VERSION, lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "orchestrator"}


@app.post("/v1/tasks")
async def create_task(request: dict):
    """Create and enqueue a task from TaskSpec."""
    # TODO: Implement task creation
    # 1. Validate TaskSpec against schema
    # 2. Check Scope Guard (pre-flight)
    # 3. Determine if approval needed (C2/C3)
    # 4. Create task record in DB
    # 5. Enqueue for cell supervisor
    return {"task_id": "uuid", "status": "pending_approval"}


@app.get("/v1/tasks/{task_id}")
async def get_task(task_id: str):
    """Get task status and results."""
    return {"task_id": task_id, "status": "running", "progress": 50}


@app.post("/v1/tasks/{task_id}/cancel")
async def cancel_task(task_id: str):
    """Cancel a running task."""
    return {"task_id": task_id, "status": "cancelled"}


@app.get("/v1/tasks/{task_id}/artifacts")
async def list_task_artifacts(task_id: str):
    """List artifacts produced by task."""
    return {"artifacts": []}


@app.get("/v1/tasks/{task_id}/findings")
async def list_task_findings(task_id: str):
    """List findings from task."""
    return {"findings": []}
