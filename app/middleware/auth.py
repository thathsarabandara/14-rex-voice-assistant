"""JWT validation middleware."""
from __future__ import annotations

import logging
from typing import Any

import jwt
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config.settings import settings

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Any:
        if request.url.path.startswith(("/docs", "/openapi.json", "/metrics", "/health")):
            return await call_next(request)
            
        if request.url.path.startswith("/internal"):
            # Handled by InternalAuthMiddleware
            return await call_next(request)

        # Allow WebSocket routes to bypass standard AuthMiddleware if they handle auth via query or initial message
        if request.url.path.startswith("/api/v1/ws"):
             return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse({"success": False, "error": "Missing or invalid token"}, status_code=401)

        token = auth_header.split(" ")[1]
        try:
            payload = jwt.decode(
                token,
                settings.USER_JWT_SECRET_KEY,
                algorithms=[settings.USER_JWT_ALGORITHM],
                issuer=settings.USER_JWT_ISSUER,
                audience=settings.USER_JWT_AUDIENCE,
            )
            request.state.user_id = payload.get("sub")
        except jwt.ExpiredSignatureError:
            return JSONResponse({"success": False, "error": "Token expired"}, status_code=401)
        except jwt.InvalidTokenError as exc:
            logger.warning("Invalid token: %s", exc)
            return JSONResponse({"success": False, "error": "Invalid token"}, status_code=401)

        return await call_next(request)
