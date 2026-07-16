"""Base HTTPX client with internal-token auth and request-ID propagation."""
from __future__ import annotations

import logging
import uuid
from typing import Any

import httpx

from app.config.settings import settings

logger = logging.getLogger(__name__)

_TIMEOUT = httpx.Timeout(10.0, connect=5.0)


class ServiceClientError(Exception):
    def __init__(self, service: str, status_code: int, detail: Any = None) -> None:
        self.service = service
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"{service} returned {status_code}: {detail}")


class BaseServiceClient:
    """Shared HTTPX client with internal auth."""

    service_name: str = "unknown"

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._client: httpx.AsyncClient | None = None

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self._base_url,
                timeout=_TIMEOUT,
                headers={
                    "X-Internal-Token": settings.INTERNAL_SERVICE_TOKEN,
                    "X-Request-ID": str(uuid.uuid4()),
                },
            )
        return self._client

    async def _get(self, path: str, **kwargs: Any) -> dict[str, Any]:
        client = self._get_client()
        try:
            resp = await client.get(path, **kwargs)
            resp.raise_for_status()
            return resp.json()  # type: ignore[no-any-return]
        except httpx.HTTPStatusError as exc:
            raise ServiceClientError(
                self.service_name, exc.response.status_code, exc.response.text
            ) from exc
        except httpx.RequestError as exc:
            raise ServiceClientError(self.service_name, 503, str(exc)) from exc

    async def _post(self, path: str, json: Any = None, **kwargs: Any) -> dict[str, Any]:
        client = self._get_client()
        try:
            resp = await client.post(path, json=json, **kwargs)
            resp.raise_for_status()
            return resp.json()  # type: ignore[no-any-return]
        except httpx.HTTPStatusError as exc:
            raise ServiceClientError(
                self.service_name, exc.response.status_code, exc.response.text
            ) from exc
        except httpx.RequestError as exc:
            raise ServiceClientError(self.service_name, 503, str(exc)) from exc

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()
