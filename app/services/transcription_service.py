"""Transcription logic wrapper."""
from __future__ import annotations

import logging
from typing import Any

from app.ai.speech_to_text import SpeechToText
from app.ai.language_detector import LanguageDetector
from app.schemas.transcription import TranscriptionResult

logger = logging.getLogger(__name__)


class TranscriptionService:
    def __init__(self) -> None:
        self.stt = SpeechToText()
        self.language_detector = LanguageDetector()

    def transcribe(self, audio_array: Any, language: str | None = None) -> TranscriptionResult:
        if not self.stt.is_ready():
            self.stt.load()
            
        result = self.stt.transcribe(audio_array, language=language)
        result.language = self.language_detector.validate(result.language)
        return result

transcription_service = TranscriptionService()
