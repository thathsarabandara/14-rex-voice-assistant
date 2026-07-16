"""Language detection from Whisper transcription metadata."""
from __future__ import annotations

SUPPORTED_LANGUAGES = {"en", "si", "ta"}
_LANGUAGE_NAMES = {"en": "English", "si": "Sinhala", "ta": "Tamil"}


class LanguageDetector:
    """Validate and normalise language codes from Whisper output."""

    def __init__(self, default_language: str = "en") -> None:
        self.default_language = default_language

    def validate(self, language_code: str) -> str:
        """Return language_code if supported, else default."""
        lang = language_code.lower().strip()
        return lang if lang in SUPPORTED_LANGUAGES else self.default_language

    def get_name(self, language_code: str) -> str:
        return _LANGUAGE_NAMES.get(language_code, language_code)
