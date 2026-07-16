"""Voice interaction history routes."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.voice_interaction import VoiceInteraction
from app.schemas.common import PaginatedResponse
from app.schemas.interaction import VoiceInteractionRead

router = APIRouter(tags=["Interactions"])


@router.get("", response_model=PaginatedResponse[VoiceInteractionRead])
async def list_interactions(
    robot_id: str,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """List voice interaction history for a robot."""
    stmt = (
        select(VoiceInteraction)
        .where(VoiceInteraction.robot_id == robot_id)
        .order_by(VoiceInteraction.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(stmt)
    interactions = result.scalars().all()
    
    return PaginatedResponse(
        data=[VoiceInteractionRead.model_validate(i) for i in interactions],
        total=len(interactions), # Simplification, should be a COUNT query ideally
        page=offset // limit + 1,
        page_size=limit,
    )
