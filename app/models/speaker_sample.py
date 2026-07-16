from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class SpeakerSample(Base):
    """Optional reference audio sample for a speaker profile."""

    __tablename__ = "speaker_samples"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    speaker_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("speaker_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # MinIO object key – nullable if raw audio retention is disabled
    storage_object_key: Mapped[str | None] = mapped_column(String(500), nullable=True)

    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    quality_score: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    speaker_profile: Mapped["SpeakerProfile"] = relationship(  # noqa: F821
        "SpeakerProfile", back_populates="samples"
    )
