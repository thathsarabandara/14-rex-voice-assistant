"""Periodic cleanup of expired audio files and old interaction records."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta

from app.config.database import AsyncSessionLocal
from app.config.storage import get_minio_client
from app.config.settings import settings

logger = logging.getLogger(__name__)

_task: asyncio.Task[None] | None = None
_CLEANUP_INTERVAL = 3600  # 1 hour

async def _cleanup_loop() -> None:
    while True:
        try:
            await _run_cleanup()
        except asyncio.CancelledError:
            logger.info("Cleanup worker stopped")
            break
        except Exception as exc:
            logger.error("Cleanup worker failed: %s", exc)
        await asyncio.sleep(_CLEANUP_INTERVAL)

async def _run_cleanup() -> None:
    logger.info("Running periodic cleanup")
    # Clean up old records from DB if needed
    # Clean up old audio from MinIO if retention is disabled
    # This is a stub for the full implementation
    pass

async def start_cleanup_worker() -> None:
    global _task
    if _task is None:
        _task = asyncio.create_task(_cleanup_loop())

async def stop_cleanup_worker() -> None:
    global _task
    if _task is not None:
        _task.cancel()
        try:
            await _task
        except asyncio.CancelledError:
            pass
        _task = None
