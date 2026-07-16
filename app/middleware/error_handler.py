"""Global exception handler."""
from __future__ import annotations

import logging
from typing import Any

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Any:
        try:
            return await call_next(request)
        except Exception as exc:
            logger.exception("Unhandled exception in request %s %s: %s", request.method, request.url.path, exc)
            return JSONResponse(
                {"success": False, "error": "Internal server error"},
                status_code=500,
            )
