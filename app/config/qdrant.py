from __future__ import annotations

import logging

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams

from app.config.settings import settings

logger = logging.getLogger(__name__)

_qdrant_client: AsyncQdrantClient | None = None

# Speaker embedding dimensionality (ECAPA-TDNN outputs 192-dim)
SPEAKER_EMBEDDING_DIM = 192


def get_qdrant_client() -> AsyncQdrantClient:
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = AsyncQdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY or None,
            timeout=10,
        )
    return _qdrant_client


async def ensure_collections() -> None:
    """Create required Qdrant collections if they do not exist."""
    client = get_qdrant_client()
    existing = {c.name for c in await client.get_collections()}

    if settings.QDRANT_SPEAKER_COLLECTION not in existing:
        await client.create_collection(
            collection_name=settings.QDRANT_SPEAKER_COLLECTION,
            vectors_config=VectorParams(
                size=SPEAKER_EMBEDDING_DIM,
                distance=Distance.COSINE,
            ),
        )
        logger.info("Created Qdrant collection: %s", settings.QDRANT_SPEAKER_COLLECTION)
