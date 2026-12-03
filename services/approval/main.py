"""Approval Service - Multi-party approval workflow"""

import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import structlog
from fastapi import FastAPI, HTTPException
from shared.config import settings
from shared.database import session_context as get_async_session
from shared.models import Approval, ApprovalDecision, ApprovalTokenUse, Engagement

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("approval_started", version=settings.VERSION)
    yield
    logger.info("approval_stopped")


app = FastAPI(
    title="Sylvie - Approval Service", version=settings.VERSION, lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "approval"}


@app.post("/v1/request")
async def request_approval(request: dict):
    """
    Request approval for a high-risk action.

    Input: { "engagement_id": "uuid", "task_id": "uuid", "requested_by": "uuid",
             "action_hash": "sha256", "action_card": {...}, "quorum": 1, "level": "C2" }
    Output: { "approval_id": "uuid", "token": "...", "expires_at": "..." }
    """
    engagement_id = request.get("engagement_id")
    task_id = request.get("task_id")
    requested_by = request.get("requested_by")
    action_hash = request.get("action_hash")
    action_card = request.get("action_card", {})
    quorum = request.get("quorum", settings.APPROVAL_DEFAULT_QUORUM)
    level = request.get("level", "C2")

    if not all([engagement_id, requested_by, action_hash]):
        raise HTTPException(status_code=400, detail="missing_required_fields")

    # Get org_id from engagement
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(Engagement.org_id).where(Engagement.id == UUID(engagement_id)),
        )
        org_id = result.scalar_one_or_none()

        if not org_id:
            raise HTTPException(status_code=404, detail="engagement_not_found")

    # Generate approval token (JWT-like but simple)
    token = secrets.token_urlsafe(32)
    hashlib.sha256(token.encode()).hexdigest()
    expires_at = datetime.utcnow() + timedelta(minutes=settings.APPROVAL_TOKEN_EXPIRY_MINUTES)

    approval_id = uuid4()

    async with get_async_session() as session:
        approval = Approval(
            id=approval_id,
            org_id=org_id,
            engagement_id=UUID(engagement_id),
            task_id=UUID(task_id) if task_id else None,
            requested_by=UUID(requested_by),
            level=level,
            action=action_hash,
            context=action_card,
            quorum=quorum,
            expires_at=expires_at,
        )
        session.add(approval)
        await session.commit()

    # TODO: Notify approvers via webhook/email/Telegram

    return {
        "approval_id": str(approval_id),
        "token": token,
        "expires_at": expires_at.isoformat(),
        "status": "pending",
    }


@app.post("/v1/approvals/verify")
async def verify_approval(request: dict):
    """
    Verify approval token.

    Input: { "token": "...", "engagement_id": "uuid" }
    Output: { "valid": true, "approval_id": "...", "level": "C2", "quorum_met": true }
    """
    token = request.get("token")
    engagement_id = request.get("engagement_id")

    if not token or not engagement_id:
        return {"valid": False, "reason": "missing_parameters"}

    hashlib.sha256(token.encode()).hexdigest()

    async with get_async_session() as session:
        from sqlalchemy import select

        # Find any pending approval for this engagement
        result = await session.execute(
            select(Approval)
            .where(Approval.engagement_id == UUID(engagement_id))
            .where(Approval.status == "pending")
            .where(Approval.expires_at > datetime.utcnow())
            .order_by(Approval.created_at.desc())
            .limit(1),
        )
        approval = result.scalar_one_or_none()

        if not approval:
            return {"valid": False, "reason": "not_found_or_expired"}

        # Check if token was already used for this approval
        token_use = await session.execute(
            select(ApprovalTokenUse).where(ApprovalTokenUse.approval_id == approval.id),
        )
        if token_use.scalar_one_or_none():
            return {"valid": False, "reason": "token_already_used"}

        # Check quorum
        decisions = await session.execute(
            select(ApprovalDecision).where(ApprovalDecision.approval_id == approval.id),
        )
        approve_count = sum(1 for d in decisions.scalars() if d.decision == "approve")
        quorum_met = approve_count >= approval.quorum

        return {
            "valid": quorum_met,
            "approval_id": str(approval.id),
            "level": approval.level,
            "quorum": approval.quorum,
            "approve_count": approve_count,
            "quorum_met": quorum_met,
            "expires_at": approval.expires_at.isoformat(),
        }


@app.get("/v1/approvals/{approval_id}")
async def get_approval(approval_id: str):
    """Get approval status."""
    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(Approval).where(Approval.id == UUID(approval_id)))
        approval = result.scalar_one_or_none()

        if not approval:
            return {"error": "not_found"}

        decisions = await session.execute(
            select(ApprovalDecision).where(ApprovalDecision.approval_id == approval.id),
        )

        return {
            "approval_id": str(approval.id),
            "engagement_id": str(approval.engagement_id),
            "task_id": str(approval.task_id) if approval.task_id else None,
            "level": approval.level,
            "status": approval.status,
            "quorum": approval.quorum,
            "expires_at": approval.expires_at.isoformat(),
            "decisions": [
                {
                    "approver_id": str(d.approver_id),
                    "decision": d.decision,
                    "comment": d.comment,
                    "decided_at": d.decided_at.isoformat(),
                }
                for d in decisions.scalars()
            ],
        }


@app.post("/v1/approvals/{approval_id}/decide")
async def decide_approval(approval_id: str, request: dict):
    """
    Submit approval decision.

    Input: { "decision": "approve|deny", "comment": "...", "decided_by": "uuid" }
    """
    decision = request.get("decision")
    comment = request.get("comment", "")
    decided_by = request.get("decided_by")

    if decision not in ("approve", "deny") or not decided_by:
        return {"error": "invalid_parameters"}

    async with get_async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(Approval).where(Approval.id == UUID(approval_id)))
        approval = result.scalar_one_or_none()

        if not approval:
            return {"error": "not_found"}

        if approval.status != "pending":
            return {"error": "already_decided", "status": approval.status}

        if approval.expires_at < datetime.now(timezone.utc):
            approval.status = "expired"
            await session.commit()
            return {"error": "expired"}

        # Record decision
        approval_decision = ApprovalDecision(
            approval_id=approval.id,
            approver_id=UUID(decided_by),
            decision=decision,
            comment=comment,
        )
        session.add(approval_decision)

        # Check quorum
        decisions = await session.execute(
            select(ApprovalDecision).where(ApprovalDecision.approval_id == approval.id),
        )
        approve_count = sum(1 for d in decisions.scalars() if d.decision == "approve")
        deny_count = sum(1 for d in decisions.scalars() if d.decision == "deny")

        if deny_count > 0:
            approval.status = "rejected"
        elif approve_count >= approval.quorum:
            approval.status = "approved"

        approval.decided_by = UUID(decided_by)
        approval.decided_at = datetime.utcnow()
        await session.commit()

        return {
            "approval_id": approval_id,
            "status": approval.status,
            "decision": decision,
            "decided_by": decided_by,
            "comment": comment,
            "decided_at": approval.decided_at.isoformat(),
            "approve_count": approve_count,
            "quorum": approval.quorum,
        }


@app.get("/v1/approvals")
async def list_approvals(status: str = None, engagement_id: str = None):
    """List approvals with filters."""
    async with get_async_session() as session:
        from sqlalchemy import select

        query = select(Approval)
        if status:
            query = query.where(Approval.status == status)
        if engagement_id:
            query = query.where(Approval.engagement_id == UUID(engagement_id))
        query = query.order_by(Approval.created_at.desc()).limit(100)

        result = await session.execute(query)
        approvals = result.scalars().all()

        return {
            "approvals": [
                {
                    "approval_id": str(a.id),
                    "engagement_id": str(a.engagement_id),
                    "task_id": str(a.task_id) if a.task_id else None,
                    "level": a.level,
                    "status": a.status,
                    "quorum": a.quorum,
                    "expires_at": a.expires_at.isoformat(),
                    "created_at": a.created_at.isoformat(),
                }
                for a in approvals
            ],
        }


import hashlib
