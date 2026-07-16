from __future__ import annotations

from typing import Any

from app.clients.base import BaseServiceClient
from app.config.settings import settings


class AgentClient(BaseServiceClient):
    """Client for the REX Agent Runtime."""

    service_name = "agent-runtime"

    def __init__(self) -> None:
        super().__init__(settings.AGENT_SERVICE_URL)

    async def create_task(self, task: dict[str, Any]) -> dict[str, Any]:
        """Submit a multi-step agent task. No automatic retry."""
        return await self._post("/internal/v1/tasks", json=task)

    async def get_task_status(self, task_id: str) -> dict[str, Any]:
        return await self._get(f"/internal/v1/tasks/{task_id}")

    async def cancel_task(self, task_id: str) -> dict[str, Any]:
        return await self._post(f"/internal/v1/tasks/{task_id}/cancel")
