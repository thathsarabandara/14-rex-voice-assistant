from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class VoiceResponse(Base):
    """TTS-generated audio response record."""

    __tablename__ = "voice_responses"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    interaction_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("voice_interactions.id", ondelete="SET NULL"), nullable=True
    )

    response_text: Mapped[str] = mapped_column(Text, nullable=False)
    audio_object_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    duration_seconds: Mapped[float | None] = mapped_column(nullable=True)
    language: Mapped[str] = mapped_column(String(10), default="en")

    # PENDING | READY | FAILED | EXPIRED
    status: Mapped[str] = mapped_column(String(20), default="PENDING")

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
