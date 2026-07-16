from __future__ import annotations

from typing import Any

from app.clients.base import BaseServiceClient
from app.config.settings import settings


class RobotClient(BaseServiceClient):
    """Client for the REX Robot Service."""

    service_name = "robot-service"

    def __init__(self) -> None:
        super().__init__(settings.ROBOT_SERVICE_URL)

    async def get_robot_state(self, robot_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/state")

    async def verify_ownership(self, robot_id: str, user_id: str) -> bool:
        """Return True if user owns the robot."""
        try:
            data = await self._get(
                f"/internal/v1/robots/{robot_id}/ownership",
                params={"user_id": user_id},
            )
            return bool(data.get("data", {}).get("owns", False))
        except Exception:
            return False

    async def execute_command(
        self, robot_id: str, command: dict[str, Any]
    ) -> dict[str, Any]:
        """Send a robot command. No automatic retry – physical action."""
        return await self._post(f"/internal/v1/robots/{robot_id}/commands", json=command)

    async def is_online(self, robot_id: str) -> bool:
        try:
            state = await self.get_robot_state(robot_id)
            return state.get("data", {}).get("online", False)
        except Exception:
            return False
