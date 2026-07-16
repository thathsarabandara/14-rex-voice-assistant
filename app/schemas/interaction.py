from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel


class InteractionStatus(str, Enum):
    RECEIVED = "RECEIVED"
    VERIFYING_SPEAKER = "VERIFYING_SPEAKER"
    TRANSCRIBING = "TRANSCRIBING"
    PROCESSING = "PROCESSING"
    AWAITING_CONFIRMATION = "AWAITING_CONFIRMATION"
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class VoiceCommandRequest(BaseModel):
    text: str
    source: str = "WEB_MICROPHONE"
    session_id: str | None = None
    language: str | None = None


class VoiceInteractionRead(BaseModel):
    id: str
    robot_id: str
    user_id: str | None
    speaker_profile_id: str | None
    session_id: str | None
    source: str
    language: str | None
    transcription: str | None
    speaker_status: str | None
    speaker_similarity: float | None
    intent: str | None
    intent_confidence: float | None
    entities: dict[str, Any] | None
    classification: str | None
    status: str
    response_text: str | None
    processing_time_ms: int | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
