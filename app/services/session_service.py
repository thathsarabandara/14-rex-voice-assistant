"""Redis-backed conversation context."""
from __future__ import annotations

import json
import logging
import uuid
from typing import Any

from app.config.redis import get_redis_client
from app.config.settings import settings

logger = logging.getLogger(__name__)


class SessionService:
    async def get_or_create_session(self, session_id: str | None, robot_id: str, user_id: str | None = None) -> str:
        if not session_id:
            session_id = str(uuid.uuid4())
            
        redis = get_redis_client()
        key = f"rex:voice:session:{session_id}"
        
        exists = await redis.exists(key)
        if not exists:
            data = {
                "session_id": session_id,
                "robot_id": robot_id,
                "user_id": user_id,
                "history": [],
            }
            await redis.setex(key, settings.VOICE_SESSION_TIMEOUT_SECONDS, json.dumps(data))
            
        return session_id

    async def update_session(self, session_id: str, updates: dict[str, Any]) -> None:
        redis = get_redis_client()
        key = f"rex:voice:session:{session_id}"
        
        data_str = await redis.get(key)
        if data_str:
            data = json.loads(data_str) # type: ignore
            data.update(updates)
            await redis.setex(key, settings.VOICE_SESSION_TIMEOUT_SECONDS, json.dumps(data))

    async def get_session(self, session_id: str) -> dict[str, Any] | None:
        redis = get_redis_client()
        key = f"rex:voice:session:{session_id}"
        data_str = await redis.get(key)
        if data_str:
            return json.loads(data_str) # type: ignore
        return None

session_service = SessionService()
