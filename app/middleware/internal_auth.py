"""Internal token validation middleware."""
from __future__ import annotations

import logging
from typing import Any

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config.settings import settings

logger = logging.getLogger(__name__)


class InternalAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Any:
        if not request.url.path.startswith("/internal"):
            return await call_next(request)

        token = request.headers.get("X-Internal-Token")
        if not token or token != settings.INTERNAL_SERVICE_TOKEN:
            logger.warning("Unauthorized internal request to %s", request.url.path)
            return JSONResponse({"success": False, "error": "Unauthorized internal token"}, status_code=403)

        return await call_next(request)
