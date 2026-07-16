from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class VoiceConfiguration(Base):
    """Per-robot voice assistant configuration."""

    __tablename__ = "voice_configurations"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    robot_id: Mapped[str] = mapped_column(String(36), nullable=False, unique=True, index=True)

    # Feature flags
    wake_word_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    speaker_verification_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    allow_unregistered_emergency_stop: Mapped[bool] = mapped_column(Boolean, default=True)
    speech_to_text_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    intent_recognition_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    text_to_speech_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    voice_confirmations_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    vision_context_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    agent_runtime_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    interaction_history_enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    # Voice preferences
    language: Mapped[str] = mapped_column(String(10), default="en")
    voice_name: Mapped[str] = mapped_column(String(100), default="en_voice")
    speaking_rate: Mapped[float] = mapped_column(Float, default=1.0)

    # Thresholds
    speaker_identified_threshold: Mapped[float] = mapped_column(Float, default=0.78)
    speaker_uncertain_threshold: Mapped[float] = mapped_column(Float, default=0.65)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
