"""Speaker management routes."""
from __future__ import annotations

import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.speaker_profile import SpeakerProfile
from app.schemas.common import APIResponse, ErrorResponse
from app.schemas.speaker import SpeakerProfileRead, SpeakerStatus
from app.services.speaker_service import speaker_service
from app.services.ownership_service import ownership_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Speakers"])


@router.post(
    "",
    response_model=APIResponse[SpeakerProfileRead],
    responses={400: {"model": ErrorResponse}, 403: {"model": ErrorResponse}},
)
async def register_speaker(
    robot_id: str,
    display_name: Annotated[str, Form(...)],
    audio_sample_1: Annotated[UploadFile, File(...)],
    audio_sample_2: Annotated[UploadFile, File(...)],
    audio_sample_3: Annotated[UploadFile, File(...)],
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Register a new speaker profile with at least 3 audio samples."""
    # In a real app, user_id comes from AuthMiddleware via request.state.user_id
    user_id = "mock-user-id" 
    
    if not await ownership_service.verify_ownership(user_id, robot_id):
        raise HTTPException(status_code=403, detail="Not authorized to manage speakers for this robot")

    samples = [
        (await audio_sample_1.read(), 3.0), # Mocking duration extraction for simplicity here
        (await audio_sample_2.read(), 3.0),
        (await audio_sample_3.read(), 3.0),
    ]

    profile = await speaker_service.register_speaker(db, user_id, robot_id, display_name, samples)
    if not profile:
        raise HTTPException(status_code=400, detail="Failed to register speaker. Ensure audio is consistent and contains speech.")

    return APIResponse(data=SpeakerProfileRead.model_validate(profile))


@router.get("", response_model=APIResponse[list[SpeakerProfileRead]])
async def list_speakers(
    robot_id: str,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """List all speaker profiles for a robot."""
    stmt = select(SpeakerProfile).where(SpeakerProfile.robot_id == robot_id)
    result = await db.execute(stmt)
    profiles = result.scalars().all()
    
    return APIResponse(data=[SpeakerProfileRead.model_validate(p) for p in profiles])


@router.get("/{speaker_profile_id}", response_model=APIResponse[SpeakerProfileRead])
async def get_speaker(
    robot_id: str,
    speaker_profile_id: str,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Get a specific speaker profile."""
    stmt = select(SpeakerProfile).where(
        SpeakerProfile.id == speaker_profile_id,
        SpeakerProfile.robot_id == robot_id,
    )
    profile = (await db.execute(stmt)).scalar_one_or_none()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Speaker profile not found")
        
    return APIResponse(data=SpeakerProfileRead.model_validate(profile))
