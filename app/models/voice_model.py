from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class VoiceModel(Base):
    """Tracks AI model status per model key."""

    __tablename__ = "voice_models"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    # speaker-verifier | speech-to-text | voice-activity-detector |
    # wake-word-detector | intent-classifier | text-to-speech | anti-spoof-model
    model_key: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    # DISABLED | LOADING | READY | FAILED | UNAVAILABLE
    status: Mapped[str] = mapped_column(String(20), default="DISABLED")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    model_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
