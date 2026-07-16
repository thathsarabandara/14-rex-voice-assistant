"""Voice configuration management routes."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.voice_configuration import VoiceConfiguration
from app.schemas.common import APIResponse
from app.schemas.configuration import VoiceConfigRead, VoiceConfigUpdate

router = APIRouter(tags=["Configuration"])


@router.get("", response_model=APIResponse[VoiceConfigRead])
async def get_voice_config(
    robot_id: str,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Get voice configuration for a robot."""
    stmt = select(VoiceConfiguration).where(VoiceConfiguration.robot_id == robot_id)
    config = (await db.execute(stmt)).scalar_one_or_none()
    
    if not config:
        # Create default if it doesn't exist
        config = VoiceConfiguration(robot_id=robot_id)
        db.add(config)
        await db.commit()
        await db.refresh(config)
        
    return APIResponse(data=VoiceConfigRead.model_validate(config))


@router.put("", response_model=APIResponse[VoiceConfigRead])
async def update_voice_config(
    robot_id: str,
    update_data: VoiceConfigUpdate,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Update voice configuration for a robot."""
    stmt = select(VoiceConfiguration).where(VoiceConfiguration.robot_id == robot_id)
    config = (await db.execute(stmt)).scalar_one_or_none()
    
    if not config:
        config = VoiceConfiguration(robot_id=robot_id)
        db.add(config)
        
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(config, key, value)
        
    await db.commit()
    await db.refresh(config)
    
    return APIResponse(data=VoiceConfigRead.model_validate(config))
