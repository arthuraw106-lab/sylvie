"""Conversations API"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from shared.auth import get_current_user
from shared.database import get_session
from shared.models import Conversation, User
from shared.schemas import ConversationCreate, ConversationRead, ConversationUpdate
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.post("", response_model=ConversationRead, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    data: ConversationCreate,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    conversation = Conversation(
        org_id=user.org_id, engagement_id=data.engagement_id, user_id=user.id, title=data.title,
    )
    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)
    return conversation


@router.get("", response_model=list[ConversationRead])
async def list_conversations(
    engagement_id: UUID | None = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    stmt = select(Conversation).where(Conversation.org_id == user.org_id)
    if engagement_id:
        stmt = stmt.where(Conversation.engagement_id == engagement_id)
    stmt = stmt.order_by(Conversation.updated_at.desc()).limit(limit).offset(offset)
    result = await session.execute(stmt)
    return result.scalars().all()


@router.get("/{conversation_id}", response_model=ConversationRead)
async def get_conversation(
    conversation_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    conversation = await session.get(Conversation, conversation_id)
    if not conversation or conversation.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@router.patch("/{conversation_id}", response_model=ConversationRead)
async def update_conversation(
    conversation_id: UUID,
    data: ConversationUpdate,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    conversation = await session.get(Conversation, conversation_id)
    if not conversation or conversation.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(conversation, field, value)

    await session.commit()
    await session.refresh(conversation)
    return conversation


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: UUID,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    conversation = await session.get(Conversation, conversation_id)
    if not conversation or conversation.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    await session.delete(conversation)
    await session.commit()
