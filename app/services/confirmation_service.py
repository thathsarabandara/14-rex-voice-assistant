"""Confirmation flow logic backed by Redis."""
from __future__ import annotations

import json
import logging
import uuid
from typing import Any

from app.config.redis import get_redis_client
from app.config.settings import settings

logger = logging.getLogger(__name__)


class ConfirmationService:
    async def request_confirmation(
        self,
        robot_id: str,
        user_id: str,
        intent: str,
        entities: dict[str, Any],
    ) -> str:
        """Store pending confirmation in Redis and return confirmation_id."""
        confirmation_id = str(uuid.uuid4())
        redis = get_redis_client()
        key = f"rex:voice:confirmation:{confirmation_id}"
        
        data = {
            "robot_id": robot_id,
            "user_id": user_id,
            "intent": intent,
            "entities": entities,
        }
        
        await redis.setex(key, settings.CONFIRMATION_TIMEOUT_SECONDS, json.dumps(data))
        return confirmation_id

    async def get_pending_confirmation(self, confirmation_id: str) -> dict[str, Any] | None:
        """Retrieve pending confirmation data."""
        redis = get_redis_client()
        key = f"rex:voice:confirmation:{confirmation_id}"
        data = await redis.get(key)
        if data:
            return json.loads(data) # type: ignore
        return None

    async def resolve_confirmation(self, confirmation_id: str) -> None:
        """Delete confirmation record after resolution."""
        redis = get_redis_client()
        key = f"rex:voice:confirmation:{confirmation_id}"
        await redis.delete(key)

confirmation_service = ConfirmationService()
