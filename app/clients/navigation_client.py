from __future__ import annotations

from typing import Any

from app.clients.base import BaseServiceClient
from app.config.settings import settings


class NavigationClient(BaseServiceClient):
    """Client for the REX Navigation Engine."""

    service_name = "navigation-engine"

    def __init__(self) -> None:
        super().__init__(settings.NAVIGATION_SERVICE_URL)

    async def create_navigation_goal(
        self, robot_id: str, goal: dict[str, Any]
    ) -> dict[str, Any]:
        """Submit a navigation goal. No automatic retry."""
        return await self._post(f"/internal/v1/robots/{robot_id}/navigation/goals", json=goal)

    async def get_goal_status(self, robot_id: str, goal_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/robots/{robot_id}/navigation/goals/{goal_id}")

    async def cancel_goal(self, robot_id: str, goal_id: str) -> dict[str, Any]:
        return await self._post(
            f"/internal/v1/robots/{robot_id}/navigation/goals/{goal_id}/cancel"
        )
