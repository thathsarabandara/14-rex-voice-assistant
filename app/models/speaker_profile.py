from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class SpeakerProfile(Base):
    """Registered speaker profile linked to a user and robot."""

    __tablename__ = "speaker_profiles"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    robot_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    display_name: Mapped[str] = mapped_column(String(200), nullable=False)

    # ACTIVE | DISABLED | DELETED
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE", index=True)

    # UUID of the Qdrant point storing the aggregated embedding
    qdrant_point_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    sample_count: Mapped[int] = mapped_column(Integer, default=0)
    verification_threshold: Mapped[float] = mapped_column(Float, default=0.78)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    samples: Mapped[list["SpeakerSample"]] = relationship(  # noqa: F821
        "SpeakerSample", back_populates="speaker_profile", cascade="all, delete-orphan"
    )
