from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, Integer, String, Text, func
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class VoiceInteraction(Base):
    """Full record of a single voice interaction."""

    __tablename__ = "voice_interactions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    robot_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    speaker_profile_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    session_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)

    # Source: ROBOT_MICROPHONE | WEB_MICROPHONE | MOBILE_MICROPHONE | UPLOADED_AUDIO
    source: Mapped[str] = mapped_column(String(50), nullable=False)

    language: Mapped[str | None] = mapped_column(String(10), nullable=True)
    transcription: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Speaker verification
    speaker_status: Mapped[str | None] = mapped_column(String(30), nullable=True)
    speaker_similarity: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Intent
    intent: Mapped[str | None] = mapped_column(String(100), nullable=True)
    intent_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    entities: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    classification: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Status: RECEIVED | VERIFYING_SPEAKER | TRANSCRIBING | PROCESSING |
    #         AWAITING_CONFIRMATION | EXECUTING | COMPLETED | FAILED | CANCELLED | REJECTED
    status: Mapped[str] = mapped_column(String(30), default="RECEIVED", index=True)

    response_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    command_reference: Mapped[str | None] = mapped_column(String(36), nullable=True)
    goal_reference: Mapped[str | None] = mapped_column(String(36), nullable=True)

    processing_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
