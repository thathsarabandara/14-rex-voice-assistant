"""Main voice processing REST routes."""
from __future__ import annotations

import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.schemas.common import APIResponse, ErrorResponse
from app.schemas.interaction import VoiceCommandRequest, VoiceInteractionRead
from app.services.confirmation_service import confirmation_service
from app.services.voice_service import voice_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Voice Interaction"])


@router.post(
    "/sessions",
    response_model=APIResponse[VoiceInteractionRead],
    responses={400: {"model": ErrorResponse}},
)
async def process_audio_command(
    request: Request,
    robot_id: str,
    audio: Annotated[UploadFile, File(...)],
    source: Annotated[str, Form()] = "UPLOADED_AUDIO",
    session_id: Annotated[str | None, Form()] = None,
    language: Annotated[str | None, Form()] = None,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Process an uploaded or recorded audio voice command."""
    user_id = getattr(request.state, "user_id", None)
    
    audio_bytes = await audio.read()
    
    interaction = await voice_service.process_audio(
        db=db,
        robot_id=robot_id,
        user_id=user_id,
        audio_bytes=audio_bytes,
        source=source,
        session_id=session_id,
        language=language,
    )
    
    return APIResponse(data=VoiceInteractionRead.model_validate(interaction))


@router.post("/confirm", response_model=APIResponse[dict[str, str]])
async def confirm_action(
    robot_id: str,
    confirmation_id: str,
) -> Any:
    """Explicitly confirm a pending action."""
    pending = await confirmation_service.get_pending_confirmation(confirmation_id)
    if not pending or pending["robot_id"] != robot_id:
        raise HTTPException(status_code=404, detail="Confirmation not found or expired")
        
    await confirmation_service.resolve_confirmation(confirmation_id)
    
    # In a full implementation, we'd trigger execution here.
    return APIResponse(data={"status": "confirmed"})


@router.post("/cancel", response_model=APIResponse[dict[str, str]])
async def cancel_action(
    robot_id: str,
    confirmation_id: str,
) -> Any:
    """Cancel a pending action."""
    await confirmation_service.resolve_confirmation(confirmation_id)
    return APIResponse(data={"status": "cancelled"})
