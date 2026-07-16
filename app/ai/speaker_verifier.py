"""SpeechBrain ECAPA-TDNN speaker verification wrapper."""
from __future__ import annotations

import logging
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)

_EMBEDDING_DIM = 192


class SpeakerVerifier:
    """
    Generates 192-dim speaker embeddings using SpeechBrain ECAPA-TDNN.

    Falls back gracefully on CPU or when the model is unavailable.
    """

    def __init__(self, model_name: str = "speechbrain/spkrec-ecapa-voxceleb") -> None:
        self.model_name = model_name
        self._model: Any | None = None
        self._loaded = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self) -> None:
        """Lazy-load the ECAPA-TDNN model."""
        try:
            from speechbrain.inference.speaker import EncoderClassifier  # type: ignore

            self._model = EncoderClassifier.from_hparams(
                source=self.model_name,
                run_opts={"device": self._resolve_device()},
                savedir=f"models/speechbrain/{self.model_name.replace('/', '_')}",
            )
            self._loaded = True
            logger.info("SpeechBrain ECAPA-TDNN loaded: %s", self.model_name)
        except Exception as exc:
            logger.warning("SpeechBrain not available – embeddings will be random stubs: %s", exc)
            self._loaded = False

    def is_ready(self) -> bool:
        return self._loaded

    # ── Embedding API ─────────────────────────────────────────────────────────

    def embed(self, audio: np.ndarray, sample_rate: int = 16_000) -> np.ndarray:
        """
        Generate a speaker embedding for a single audio array.

        Returns a float32 numpy array of shape (EMBEDDING_DIM,).
        """
        if self._loaded and self._model is not None:
            return self._ecapa_embed(audio, sample_rate)
        # Stub: return deterministic random based on audio energy (tests only)
        return self._stub_embed(audio)

    def aggregate_embeddings(self, embeddings: list[np.ndarray]) -> np.ndarray:
        """Compute the mean of multiple embeddings."""
        if not embeddings:
            raise ValueError("No embeddings to aggregate")
        stacked = np.stack(embeddings, axis=0)
        return stacked.mean(axis=0).astype(np.float32)

    def cosine_similarity(self, emb_a: np.ndarray, emb_b: np.ndarray) -> float:
        """Compute cosine similarity between two embedding vectors."""
        a = emb_a / (np.linalg.norm(emb_a) + 1e-8)
        b = emb_b / (np.linalg.norm(emb_b) + 1e-8)
        return float(np.dot(a, b))

    # ── Private helpers ───────────────────────────────────────────────────────

    def _ecapa_embed(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        import torch

        waveform = torch.from_numpy(audio).unsqueeze(0).float()
        with torch.no_grad():
            embedding = self._model.encode_batch(waveform)
        return embedding.squeeze().cpu().numpy().astype(np.float32)

    @staticmethod
    def _stub_embed(audio: np.ndarray) -> np.ndarray:
        """Deterministic stub embedding for testing without GPU/SpeechBrain."""
        rng = np.random.default_rng(int(np.abs(audio).sum() * 1000) % (2**31))
        emb = rng.standard_normal(_EMBEDDING_DIM).astype(np.float32)
        return emb / (np.linalg.norm(emb) + 1e-8)

    @staticmethod
    def _resolve_device() -> str:
        try:
            import torch

            return "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            return "cpu"
