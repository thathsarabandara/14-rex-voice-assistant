"""Qdrant operations for speaker embeddings."""
from __future__ import annotations

import logging
from typing import Any

from qdrant_client.models import FieldCondition, Filter, MatchValue, PointStruct, UpdateStatus

from app.config.qdrant import get_qdrant_client
from app.config.settings import settings

logger = logging.getLogger(__name__)


class VectorService:
    def __init__(self) -> None:
        self.collection_name = settings.QDRANT_SPEAKER_COLLECTION

    async def upsert_speaker(
        self,
        point_id: str,
        embedding: list[float],
        speaker_profile_id: str,
        user_id: str,
        robot_id: str,
        display_name: str,
        active: bool = True,
    ) -> bool:
        """Upsert a speaker embedding into Qdrant."""
        client = get_qdrant_client()
        
        payload = {
            "speaker_profile_id": speaker_profile_id,
            "user_id": user_id,
            "robot_id": robot_id,
            "display_name": display_name,
            "active": active,
        }

        point = PointStruct(id=point_id, vector=embedding, payload=payload)
        
        try:
            res = await client.upsert(
                collection_name=self.collection_name,
                points=[point],
            )
            return res.status == UpdateStatus.COMPLETED
        except Exception as exc:
            logger.error("Qdrant upsert failed: %s", exc)
            return False

    async def search_speakers(
        self,
        robot_id: str,
        embedding: list[float],
        limit: int = 1,
        active_only: bool = True,
    ) -> list[dict[str, Any]]:
        """Search for similar speakers, strictly filtered by robot_id."""
        client = get_qdrant_client()
        
        must_conditions = [
            FieldCondition(key="robot_id", match=MatchValue(value=robot_id))
        ]
        if active_only:
            must_conditions.append(
                FieldCondition(key="active", match=MatchValue(value=True))
            )
            
        try:
            results = await client.search(
                collection_name=self.collection_name,
                query_vector=embedding,
                query_filter=Filter(must=must_conditions),
                limit=limit,
                with_payload=True,
            )
            
            return [
                {
                    "point_id": str(res.id),
                    "score": res.score,
                    "payload": res.payload,
                }
                for res in results
            ]
        except Exception as exc:
            logger.error("Qdrant search failed: %s", exc)
            return []

    async def delete_speaker(self, point_id: str) -> bool:
        """Delete a speaker embedding from Qdrant."""
        client = get_qdrant_client()
        try:
            res = await client.delete(
                collection_name=self.collection_name,
                points_selector=[point_id],
            )
            return res.status == UpdateStatus.COMPLETED
        except Exception as exc:
            logger.error("Qdrant delete failed: %s", exc)
            return False

    async def set_speaker_active(self, point_id: str, active: bool) -> bool:
        """Update the active flag in the payload."""
        client = get_qdrant_client()
        try:
            res = await client.set_payload(
                collection_name=self.collection_name,
                payload={"active": active},
                points=[point_id],
            )
            return res.status == UpdateStatus.COMPLETED
        except Exception as exc:
            logger.error("Qdrant set_payload failed: %s", exc)
            return False

vector_service = VectorService()
