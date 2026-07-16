"""AI model lifecycle management routes."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.ai.model_manager import model_manager
from app.schemas.common import APIResponse

router = APIRouter(tags=["Models"])


@router.get("", response_model=APIResponse[dict[str, str]])
async def list_models(robot_id: str) -> Any:
    """List all AI models and their current status."""
    return APIResponse(data=model_manager.all_statuses())


@router.put("/{model_key}/state", response_model=APIResponse[dict[str, str]])
async def update_model_state(
    robot_id: str,
    model_key: str,
    enabled: bool,
) -> Any:
    """Enable or disable a specific AI model."""
    try:
        model_manager.set_enabled(model_key, enabled)
        return APIResponse(data={model_key: model_manager.get_status(model_key).value})
    except KeyError:
        return APIResponse(success=False, message="Unknown model key")
