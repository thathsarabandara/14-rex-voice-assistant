"""MinIO operations for audio storage."""
from __future__ import annotations

import io
import logging
from typing import Any

from app.config.storage import get_minio_client
from app.config.settings import settings

logger = logging.getLogger(__name__)


class StorageService:
    def __init__(self) -> None:
        self.bucket_name = settings.MINIO_BUCKET

    def upload_audio(self, object_name: str, audio_bytes: bytes, content_type: str = "audio/wav") -> bool:
        """Upload audio bytes to MinIO."""
        client = get_minio_client()
        try:
            data = io.BytesIO(audio_bytes)
            client.put_object(
                self.bucket_name,
                object_name,
                data,
                length=len(audio_bytes),
                content_type=content_type,
            )
            return True
        except Exception as exc:
            logger.error("MinIO upload failed for %s: %s", object_name, exc)
            return False

    def delete_audio(self, object_name: str) -> bool:
        """Delete an audio object from MinIO."""
        client = get_minio_client()
        try:
            client.remove_object(self.bucket_name, object_name)
            return True
        except Exception as exc:
            logger.error("MinIO delete failed for %s: %s", object_name, exc)
            return False

    def get_presigned_url(self, object_name: str, expires_seconds: int = 3600) -> str:
        """Get a presigned GET URL for an audio object."""
        from datetime import timedelta
        client = get_minio_client()
        try:
            return client.presigned_get_object(
                self.bucket_name,
                object_name,
                expires=timedelta(seconds=expires_seconds),
            )
        except Exception as exc:
            logger.error("MinIO presigned URL failed for %s: %s", object_name, exc)
            return ""

storage_service = StorageService()
