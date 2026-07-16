"""Piper TTS wrapper – generates WAV bytes from text."""
from __future__ import annotations

import logging
import os
import subprocess
import tempfile
from typing import Any

logger = logging.getLogger(__name__)


class TextToSpeech:
    """
    Piper TTS wrapper.

    Falls back to a silent WAV stub when Piper is unavailable (CI/tests).
    """

    def __init__(self, model_path: str = "models/piper/en_voice.onnx") -> None:
        self.model_path = model_path
        self._available = False

    def load(self) -> None:
        if os.path.exists(self.model_path):
            self._available = True
            logger.info("Piper TTS model found: %s", self.model_path)
        else:
            logger.warning(
                "Piper TTS model not found at %s – TTS will return stub audio", self.model_path
            )

    def is_ready(self) -> bool:
        return self._available

    def synthesise(self, text: str) -> bytes:
        """Return WAV bytes for the given text."""
        if self._available:
            return self._piper_synthesise(text)
        return self._stub_wav(text)

    # ── Private helpers ───────────────────────────────────────────────────────

    def _piper_synthesise(self, text: str) -> bytes:
        """Call piper CLI to synthesise speech."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            result = subprocess.run(  # noqa: S603
                ["piper", "--model", self.model_path, "--output_file", tmp_path],
                input=text.encode("utf-8"),
                capture_output=True,
                timeout=30,
            )
            if result.returncode != 0:
                logger.warning("Piper returned non-zero: %s", result.stderr.decode())
                return self._stub_wav(text)

            with open(tmp_path, "rb") as f:
                return f.read()
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            logger.warning("Piper not available: %s", exc)
            return self._stub_wav(text)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    @staticmethod
    def _stub_wav(text: str) -> bytes:
        """Return a minimal valid WAV file (silence) for testing."""
        import struct
        import wave
        import io

        duration_samples = max(16_000, len(text) * 160)  # ~0.01s per char
        audio_data = b"\x00\x00" * duration_samples

        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16_000)
            wf.writeframes(audio_data)
        return buf.getvalue()
