"""Background async task for transcription (for non-streaming)."""
from __future__ import annotations

import asyncio
import logging

logger = logging.getLogger(__name__)

# Basic placeholder for background worker. 
# Depending on the load, this could be a Celery task or a simple asyncio queue worker.

async def process_transcription_queue() -> None:
    """Mock worker to process transcription backlog if any."""
    while True:
        try:
            # Process tasks from queue here
            await asyncio.sleep(1)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.error("Transcription worker error: %s", exc)
            await asyncio.sleep(5)
