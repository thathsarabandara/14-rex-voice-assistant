"""WebSocket connections manager."""
from __future__ import annotations

import json
import logging
from typing import Any

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class WebSocketService:
    def __init__(self) -> None:
        # robot_id -> set of WebSockets
        self.active_connections: dict[str, set[WebSocket]] = {}

    async def connect(self, robot_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        if robot_id not in self.active_connections:
            self.active_connections[robot_id] = set()
        self.active_connections[robot_id].add(websocket)
        logger.info("WebSocket connected for robot %s", robot_id)

    def disconnect(self, robot_id: str, websocket: WebSocket) -> None:
        if robot_id in self.active_connections:
            self.active_connections[robot_id].discard(websocket)
            if not self.active_connections[robot_id]:
                del self.active_connections[robot_id]
        logger.info("WebSocket disconnected for robot %s", robot_id)

    async def broadcast(self, robot_id: str, message: dict[str, Any]) -> None:
        if robot_id in self.active_connections:
            # Create a list to avoid modifying the set during iteration
            for connection in list(self.active_connections[robot_id]):
                try:
                    await connection.send_json(message)
                except Exception as exc:
                    logger.warning("Failed to send WS message: %s", exc)
                    self.disconnect(robot_id, connection)

websocket_service = WebSocketService()
