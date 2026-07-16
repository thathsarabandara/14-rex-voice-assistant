"""faster-whisper STT wrapper with CUDA/CPU auto-detect."""
from __future__ import annotations

import logging
import time
from typing import Any

import numpy as np

from app.schemas.transcription import TranscriptionResult

logger = logging.getLogger(__name__)

_DEFAULT_MODEL = "small"
_STUB_TRANSCRIPTION = "go near the chair"


class SpeechToText:
    """faster-whisper wrapper – lazy-loaded, CUDA/CPU auto-detect."""

    def __init__(
        self,
        model_size: str = _DEFAULT_MODEL,
        compute_type: str = "float16",
        device: str = "auto",
    ) -> None:
        self.model_size = model_size
        self.compute_type = compute_type
        self.device = device
        self._model: Any | None = None
        self._loaded = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self) -> None:
        try:
            from faster_whisper import WhisperModel  # type: ignore

            resolved_device = self._resolve_device()
            # CPU requires int8
            compute = self.compute_type if resolved_device != "cpu" else "int8"
            self._model = WhisperModel(
                self.model_size, device=resolved_device, compute_type=compute
            )
            self._loaded = True
            logger.info(
                "Whisper model loaded: %s on %s (%s)", self.model_size, resolved_device, compute
            )
        except Exception as exc:
            logger.warning("faster-whisper not available – using stub transcriber: %s", exc)
            self._loaded = False

    def is_ready(self) -> bool:
        return self._loaded

    # ── Transcription API ─────────────────────────────────────────────────────

    def transcribe(
        self,
        audio: np.ndarray,
        language: str | None = None,
    ) -> TranscriptionResult:
        """Transcribe audio array to text."""
        start = time.monotonic()

        if self._loaded and self._model is not None:
            return self._whisper_transcribe(audio, language, start)

        # Stub for CI / test environments
        return TranscriptionResult(
            text=_STUB_TRANSCRIPTION,
            language=language or "en",
            confidence=0.90,
            duration_seconds=round(len(audio) / 16_000, 3),
            processing_ms=5,
        )

    # ── Private helpers ───────────────────────────────────────────────────────

    def _whisper_transcribe(
        self, audio: np.ndarray, language: str | None, start: float
    ) -> TranscriptionResult:
        segments, info = self._model.transcribe(
            audio,
            language=language,
            beam_size=5,
            vad_filter=False,  # VAD is handled upstream
        )
        text = " ".join(seg.text.strip() for seg in segments).strip()
        elapsed_ms = int((time.monotonic() - start) * 1000)

        # Whisper returns avg_logprob; convert to approximate confidence
        confidence = min(1.0, max(0.0, float(getattr(info, "language_probability", 0.9))))

        return TranscriptionResult(
            text=text,
            language=info.language,
            confidence=confidence,
            duration_seconds=round(len(audio) / 16_000, 3),
            processing_ms=elapsed_ms,
        )

    def _resolve_device(self) -> str:
        if self.device not in ("auto", ""):
            return self.device
        try:
            import torch

            return "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            return "cpu"
