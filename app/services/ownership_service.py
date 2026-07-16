"""Ownership verification with Redis caching."""
from __future__ import annotations

import logging
from typing import Any

from app.clients.robot_client import RobotClient
from app.config.redis import get_redis_client
from app.config.settings import settings

logger = logging.getLogger(__name__)


class OwnershipService:
    def __init__(self) -> None:
        self.robot_client = RobotClient()

    async def verify_ownership(self, user_id: str, robot_id: str) -> bool:
        """
        Verify that the user owns the robot.
        Uses Redis cache to avoid hitting Robot Service on every request.
        """
        redis = get_redis_client()
        cache_key = f"rex:voice:ownership:{user_id}:{robot_id}"
        
        try:
            cached = await redis.get(cache_key)
            if cached == "1":
                return True
            if cached == "0":
                return False
        except Exception as exc:
            logger.warning("Redis ownership cache read error: %s", exc)

        # Cache miss, check with Robot Service
        owns = await self.robot_client.verify_ownership(robot_id, user_id)
        
        try:
            val = "1" if owns else "0"
            await redis.setex(cache_key, settings.OWNERSHIP_CACHE_TTL_SECONDS, val)
        except Exception as exc:
            logger.warning("Redis ownership cache write error: %s", exc)

        return owns

ownership_service = OwnershipService()
