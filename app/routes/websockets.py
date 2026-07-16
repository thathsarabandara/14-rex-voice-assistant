"""WebSocket connection handling."""
from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.websocket_service import websocket_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["WebSockets"])


@router.websocket("")
async def voice_websocket(
    websocket: WebSocket,
    robot_id: str,
    token: str | None = None,
) -> Any:
    """
    WebSocket endpoint for real-time voice streaming and events.
    Token can be passed as query param for auth.
    """
    await websocket_service.connect(robot_id, websocket)
    
    try:
        while True:
            # We can receive binary audio chunks or JSON control messages here
            data = await websocket.receive()
            
            if "bytes" in data:
                # Handle streaming audio chunk
                audio_bytes = data["bytes"]
                # In a streaming setup, we'd pipe this to a VAD/Whisper streaming processor
                pass
            elif "text" in data:
                # Handle JSON control message
                pass
                
    except WebSocketDisconnect:
        websocket_service.disconnect(robot_id, websocket)
    except Exception as exc:
        logger.error("WebSocket error on robot %s: %s", robot_id, exc)
        websocket_service.disconnect(robot_id, websocket)
