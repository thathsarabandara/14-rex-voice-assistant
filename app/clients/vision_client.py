from __future__ import annotations

from typing import Any

from app.clients.base import BaseServiceClient
from app.config.settings import settings


class VisionClient(BaseServiceClient):
    """Client for the REX Vision AI Service."""

    service_name = "vision-ai"

    def __init__(self) -> None:
        super().__init__(settings.VISION_SERVICE_URL)

    async def get_context(self, robot_id: str) -> dict[str, Any]:
        """Get current visual context (scene, people, objects, gestures)."""
        return await self._get(f"/internal/v1/robots/{robot_id}/vision/context")

    async def find_object(self, robot_id: str, object_class: str) -> dict[str, Any]:
        return await self._get(
            f"/internal/v1/robots/{robot_id}/vision/objects",
            params={"class": object_class},
        )

    async def describe_scene(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/vision/scene")

    async def list_visible_objects(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/vision/objects")
