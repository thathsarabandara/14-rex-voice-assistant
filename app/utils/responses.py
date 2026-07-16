"""Response formatting utilities."""
from __future__ import annotations

from typing import Any

def success_response(data: Any = None, message: str | None = None) -> dict[str, Any]:
    resp = {"success": True}
    if data is not None:
        resp["data"] = data
    if message is not None:
        resp["message"] = message
    return resp

def error_response(error: str, detail: Any = None) -> dict[str, Any]:
    resp = {"success": False, "error": error}
    if detail is not None:
        resp["detail"] = detail
    return resp
