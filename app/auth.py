from __future__ import annotations

from typing import Iterable
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


def _extract_bearer_token(value: str) -> str:
    if value.lower().startswith("bearer "):
        return value[7:].strip()
    return value.strip()


class ApiKeyMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        api_keys: Iterable[str],
        header: str = "authorization",
        allow_paths: Iterable[str] | None = None,
    ) -> None:
        super().__init__(app)
        self._api_keys = {k for k in api_keys if k}
        self._header = header.lower()
        self._allow_paths = set(allow_paths or [])

    async def dispatch(self, request: Request, call_next):
        if request.url.path in self._allow_paths:
            return await call_next(request)

        if not self._api_keys:
            return await call_next(request)

        raw = request.headers.get(self._header)
        if not raw:
            return JSONResponse(
                status_code=401,
                content={"error": "Missing Authorization header"},
            )

        token = _extract_bearer_token(raw)
        if token not in self._api_keys:
            return JSONResponse(
                status_code=403,
                content={"error": "Invalid API key"},
            )

        return await call_next(request)
