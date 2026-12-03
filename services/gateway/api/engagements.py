"""Engagements API"""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from shared.auth import get_current_user
from shared.database import get_session
from shared.models import Engagement, EngagementStatus, Organization, User
from shared.schemas import EngagementCreate, EngagementRead, EngagementUpdate
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/engagements", tags=["engagements"])


@router.post("", response_model=EngagementRead, status_code=status.HTTP_201_CREATED)
async def create_engagement(
    data: EngagementCreate,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    # Verify org exists and user belongs to it
    org = await session.get(Organization, user.org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    engagement = Engagement(
        org_id=user.org_id,
        name=data.name,
        description=data.description,
        window_start=data.window_start,
        window_end=data.window_end,
        max_rate_pps=data.max_rate_pps,
        created_by=user.id,
        status=EngagementStatus.DRAFT,
    )
    session.add(engagement)
    await session.commit()
    await session.refresh(engagement)
    return engagement


@router.get("", response_model=list[EngagementRead])
async def list_engagements(
    status: EngagementStatus | None = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    stmt = select(Engagement).where(Engagement.org_id == user.org_id)
    if status:
        stmt = stmt.where(Engagement.status == status)
    stmt = stmt.order_by(Engagement.updated_at.desc()).limit(limit).offset(offset)
    result = await session.execute(stmt)
    return result.scalars().all()


@router.get("/{engagement_id}", response_model=EngagementRead)
async def get_engagement(
    engagement_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    engagement = await session.get(Engagement, engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")
    return engagement


@router.patch("/{engagement_id}", response_model=EngagementRead)
async def update_engagement(
    engagement_id: UUID,
    data: EngagementUpdate,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    engagement = await session.get(Engagement, engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "status" and value:
            try:
                value = EngagementStatus(value)
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid status: {value}")
        setattr(engagement, field, value)

    await session.commit()
    await session.refresh(engagement)
    return engagement


@router.delete("/{engagement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_engagement(
    engagement_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    engagement = await session.get(Engagement, engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")

    await session.delete(engagement)
    await session.commit()


@router.post("/{engagement_id}/activate", response_model=EngagementRead)
async def activate_engagement(
    engagement_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    engagement = await session.get(Engagement, engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")

    engagement.status = EngagementStatus.ACTIVE
    await session.commit()
    await session.refresh(engagement)
    return engagement


@router.post("/{engagement_id}/pause", response_model=EngagementRead)
async def pause_engagement(
    engagement_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    engagement = await session.get(Engagement, engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")

    engagement.status = EngagementStatus.PAUSED
    await session.commit()
    await session.refresh(engagement)
    return engagement


@router.post("/{engagement_id}/complete", response_model=EngagementRead)
async def complete_engagement(
    engagement_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    engagement = await session.get(Engagement, engagement_id)
    if not engagement or engagement.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Engagement not found")

    engagement.status = EngagementStatus.COMPLETED
    await session.commit()
    await session.refresh(engagement)
    return engagement