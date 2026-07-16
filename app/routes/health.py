"""Health and metrics routes."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health/live")
async def liveness_probe() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness_probe() -> dict[str, str]:
    # Could check DB and Kafka connection here
    return {"status": "ready"}
