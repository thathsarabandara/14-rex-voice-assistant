"""Optional wake-word detection – push-to-talk works without it."""
from __future__ import annotations

import logging
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


class WakeWordDetector:
    """
    Optional wake-word detection using openWakeWord.

    When disabled, push-to-talk mode is used instead.
    """

    def __init__(self, wake_word: str = "hey rex", enabled: bool = False) -> None:
        self.wake_word = wake_word
        self.enabled = enabled
        self._model: Any | None = None

    def load(self) -> None:
        if not self.enabled:
            logger.info("Wake-word detection disabled – push-to-talk mode active")
            return
        try:
            from openwakeword.model import Model  # type: ignore

            self._model = Model(wakeword_models=[self.wake_word], inference_framework="onnx")
            logger.info("Wake-word detector loaded: %s", self.wake_word)
        except Exception as exc:
            logger.warning("openWakeWord not available: %s", exc)
            self._model = None

    def is_ready(self) -> bool:
        return self.enabled and self._model is not None

    def contains_wake_word(self, audio: np.ndarray) -> bool:
        """Return True if the wake word is detected in the audio."""
        if not self.is_ready() or self._model is None:
            return False
        try:
            predictions = self._model.predict(audio)
            score = max(predictions.values()) if predictions else 0.0
            return float(score) > 0.5
        except Exception:
            return False
