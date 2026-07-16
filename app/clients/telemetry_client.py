from __future__ import annotations

from typing import Any

from app.clients.base import BaseServiceClient
from app.config.settings import settings


class TelemetryClient(BaseServiceClient):
    """Client for the REX Telemetry Service."""

    service_name = "telemetry-service"

    def __init__(self) -> None:
        super().__init__(settings.TELEMETRY_SERVICE_URL)

    async def get_battery(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/telemetry/battery")

    async def get_health(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/telemetry/health")

    async def get_network(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/telemetry/network")

    async def get_sensor_status(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/telemetry/sensors")
