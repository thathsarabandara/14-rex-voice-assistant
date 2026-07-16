"""AI model manager – tracks loading status of all model keys."""
from __future__ import annotations

import logging
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class ModelStatus(str, Enum):
    DISABLED = "DISABLED"
    LOADING = "LOADING"
    READY = "READY"
    FAILED = "FAILED"
    UNAVAILABLE = "UNAVAILABLE"


MODEL_KEYS = [
    "speaker-verifier",
    "speech-to-text",
    "voice-activity-detector",
    "wake-word-detector",
    "intent-classifier",
    "text-to-speech",
    "anti-spoof-model",
]


class ModelManager:
    """Central registry for all AI model instances and their statuses."""

    def __init__(self) -> None:
        self._statuses: dict[str, ModelStatus] = {k: ModelStatus.DISABLED for k in MODEL_KEYS}
        self._models: dict[str, Any] = {}

    def register(self, key: str, model: Any) -> None:
        self._models[key] = model
        self._statuses[key] = ModelStatus.DISABLED

    def load_all_enabled(self) -> None:
        """Load all registered models sequentially."""
        for key, model in self._models.items():
            self._load(key, model)

    def _load(self, key: str, model: Any) -> None:
        self._statuses[key] = ModelStatus.LOADING
        try:
            if hasattr(model, "load"):
                model.load()
            self._statuses[key] = ModelStatus.READY
            logger.info("Model ready: %s", key)
        except Exception as exc:
            self._statuses[key] = ModelStatus.FAILED
            logger.error("Model failed to load [%s]: %s", key, exc)

    def get_status(self, key: str) -> ModelStatus:
        return self._statuses.get(key, ModelStatus.UNAVAILABLE)

    def all_statuses(self) -> dict[str, str]:
        return {k: v.value for k, v in self._statuses.items()}

    def set_enabled(self, key: str, enabled: bool) -> None:
        if key not in self._models:
            raise KeyError(f"Unknown model key: {key}")
        if enabled:
            self._load(key, self._models[key])
        else:
            self._statuses[key] = ModelStatus.DISABLED

    def get_model(self, key: str) -> Any | None:
        return self._models.get(key)


# Singleton
model_manager = ModelManager()
