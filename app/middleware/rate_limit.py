"""Per-robot rate limiting via Redis."""
from __future__ import annotations

import logging
from typing import Any

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config.redis import get_redis_client

logger = logging.getLogger(__name__)

RATE_LIMIT_REQUESTS = 60
RATE_LIMIT_WINDOW_SECONDS = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Any:
        if request.url.path.startswith(("/docs", "/openapi.json", "/metrics", "/health")):
            return await call_next(request)
            
        # Extract robot_id from path: /api/v1/robots/{robot_id}/...
        path_parts = request.url.path.split("/")
        if len(path_parts) >= 5 and path_parts[1] == "api" and path_parts[3] == "robots":
            robot_id = path_parts[4]
            redis = get_redis_client()
            key = f"rex:voice:rate-limit:{robot_id}"
            
            try:
                requests = await redis.incr(key)
                if requests == 1:
                    await redis.expire(key, RATE_LIMIT_WINDOW_SECONDS)
                
                if requests > RATE_LIMIT_REQUESTS:
                    return JSONResponse(
                        {"success": False, "error": "Too many requests"}, status_code=429
                    )
            except Exception as exc:
                logger.warning("Rate limit redis error: %s", exc)

        return await call_next(request)
