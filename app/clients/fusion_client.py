from __future__ import annotations

from typing import Any

from app.clients.base import BaseServiceClient
from app.config.settings import settings


class FusionClient(BaseServiceClient):
    """Client for the REX Sensor Fusion Engine."""

    service_name = "sensor-fusion"

    def __init__(self) -> None:
        super().__init__(settings.FUSION_SERVICE_URL)

    async def get_obstacle_state(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/fusion/obstacles")

    async def get_movement_safety(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/fusion/safety")
