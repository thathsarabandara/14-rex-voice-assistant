from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class AudioSource(str, Enum):
    ROBOT_MICROPHONE = "ROBOT_MICROPHONE"
    WEB_MICROPHONE = "WEB_MICROPHONE"
    MOBILE_MICROPHONE = "MOBILE_MICROPHONE"
    UPLOADED_AUDIO = "UPLOADED_AUDIO"


class AudioFormat(str, Enum):
    WAV = "wav"
    PCM = "pcm"
    WEBM = "webm"
    OGG = "ogg"
    MP3 = "mp3"


class AudioValidationResult(BaseModel):
    valid: bool
    duration_seconds: float
    sample_rate: int
    channels: int
    format: str
    reason: str | None = None


class NormalizedAudio(BaseModel):
    """Metadata about audio after normalization to 16kHz mono 16-bit PCM."""

    duration_seconds: float
    sample_rate: int = 16000
    channels: int = 1
    num_samples: int
    format: str = "pcm16"
