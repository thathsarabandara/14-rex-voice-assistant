from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class LanguageCode(str, Enum):
    ENGLISH = "en"
    SINHALA = "si"
    TAMIL = "ta"
    AUTO = "auto"


class TranscriptionResult(BaseModel):
    text: str
    language: str
    confidence: float
    duration_seconds: float
    processing_ms: int
