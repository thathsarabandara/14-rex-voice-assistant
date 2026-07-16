"""Internal routes for downstream service communication."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.schemas.common import APIResponse

router = APIRouter(tags=["Internal"])


@router.get("/status", response_model=APIResponse[dict[str, str]])
async def get_internal_status(robot_id: str) -> Any:
    """Internal health and status check for other services."""
    return APIResponse(data={"status": "ok", "service": "voice-assistant"})
