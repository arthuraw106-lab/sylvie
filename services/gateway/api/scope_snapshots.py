"""Scope Snapshots API"""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from shared.auth import get_current_user
from shared.database import get_session
from shared.models import Engagement, ScopeSnapshot, User
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/scope-snapshots", tags=["scope-snapshots"])


class ScopeSnapshotCreate(BaseModel):
    engagement_id: UUID
    scope_json: dict = Field(..., description="Scope definition with allowed/denied CIDRs, domains")


class ScopeSnapshotRead(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    engagement_id: UUID
    scope_json: dict
    created_by: UUID
    created_at: datetime


class ScopeSnapshotUpdate(BaseModel):
    scope_json: dict | None = None


@router.post("", response_model=ScopeSnapshotRead, status_code=status.HTTP_201_CREATED)
async def create_scope_snapshot(
    data: ScopeSnapshotCreate,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    # Verify engagement exists and belongs to user's org
    engagement = await session.get(Engagement, data.engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")

    snapshot = ScopeSnapshot(
        engagement_id=data.engagement_id,
        scope_json=data.scope_json,
        created_by=user.id,
    )
    session.add(snapshot)
    await session.commit()
    await session.refresh(snapshot)
    return snapshot


@router.get("", response_model=list[ScopeSnapshotRead])
async def list_scope_snapshots(
    engagement_id: UUID | None = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    stmt = select(ScopeSnapshot).join(Engagement).where(Engagement.org_id == user.org_id)
    if engagement_id:
        stmt = stmt.where(ScopeSnapshot.engagement_id == engagement_id)
    stmt = stmt.order_by(ScopeSnapshot.created_at.desc()).limit(limit).offset(offset)
    result = await session.execute(stmt)
    return result.scalars().all()


@router.get("/engagement/{engagement_id}/latest", response_model=ScopeSnapshotRead)
async def get_latest_scope_snapshot(
    engagement_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    engagement = await session.get(Engagement, engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")

    stmt = (
        select(ScopeSnapshot)
        .where(ScopeSnapshot.engagement_id == engagement_id)
        .order_by(ScopeSnapshot.created_at.desc())
        .limit(1)
    )
    result = await session.execute(stmt)
    snapshot = result.scalars().first()
    if not snapshot:
        raise HTTPException(status_code=404, detail="No scope snapshot found for this engagement")
    return snapshot


@router.get("/{snapshot_id}", response_model=ScopeSnapshotRead)
async def get_scope_snapshot(
    snapshot_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    snapshot = await session.get(ScopeSnapshot, snapshot_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Scope snapshot not found")

    # Verify engagement belongs to user's org
    engagement = await session.get(Engagement, snapshot.engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Scope snapshot not found")

    return snapshot


@router.patch("/{snapshot_id}", response_model=ScopeSnapshotRead)
async def update_scope_snapshot(
    snapshot_id: UUID,
    data: ScopeSnapshotUpdate,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    snapshot = await session.get(ScopeSnapshot, snapshot_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Scope snapshot not found")

    engagement = await session.get(Engagement, snapshot.engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Scope snapshot not found")

    if data.scope_json is not None:
        snapshot.scope_json = data.scope_json

    await session.commit()
    await session.refresh(snapshot)
    return snapshot


@router.delete("/{snapshot_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scope_snapshot(
    snapshot_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    snapshot = await session.get(ScopeSnapshot, snapshot_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Scope snapshot not found")

    engagement = await session.get(Engagement, snapshot.engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Scope snapshot not found")

    await session.delete(snapshot)
    await session.commit()