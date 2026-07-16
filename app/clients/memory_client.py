from __future__ import annotations

from typing import Any

from app.clients.base import BaseServiceClient
from app.config.settings import settings


class MemoryClient(BaseServiceClient):
    """Client for the REX Memory Engine."""

    service_name = "memory-engine"

    def __init__(self) -> None:
        super().__init__(settings.MEMORY_SERVICE_URL)

    async def get_user_preferences(self, user_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/users/{user_id}/preferences")

    async def get_object_locations(self, robot_id: str, object_class: str) -> dict[str, Any]:
        """Query memory for previously seen locations of an object."""
        return await self._get(
            f"/internal/v1/robots/{robot_id}/memory/objects",
            params={"class": object_class},
        )
