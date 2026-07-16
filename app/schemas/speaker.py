from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class SpeakerStatus(str, Enum):
    ACTIVE = "ACTIVE"
    DISABLED = "DISABLED"
    DELETED = "DELETED"


class VerificationStatus(str, Enum):
    IDENTIFIED = "IDENTIFIED"
    UNKNOWN = "UNKNOWN"
    UNCERTAIN = "UNCERTAIN"
    SPOOF_SUSPECTED = "SPOOF_SUSPECTED"
    INSUFFICIENT_AUDIO = "INSUFFICIENT_AUDIO"


class SpeakerProfileCreate(BaseModel):
    display_name: str = Field(..., min_length=1, max_length=200)


class SpeakerProfileRead(BaseModel):
    id: str
    user_id: str
    robot_id: str
    display_name: str
    status: SpeakerStatus
    sample_count: int
    verification_threshold: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SpeakerProfileUpdate(BaseModel):
    display_name: str | None = None
    verification_threshold: float | None = None


class SpeakerVerificationResult(BaseModel):
    speaker_profile_id: str | None = None
    user_id: str | None = None
    display_name: str | None = None
    similarity: float = 0.0
    status: VerificationStatus
