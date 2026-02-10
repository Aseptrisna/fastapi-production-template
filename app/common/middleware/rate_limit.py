"""
Simple in-memory sliding-window rate limiter middleware.

When Redis is available it uses Redis; otherwise falls back to a local dict
(works fine for single-process, loses state on restart).
"""

import time

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.common.responses import error_response
from app.core.cache import get_redis
from app.core.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int | None = None) -> None:
        super().__init__(app)
        self.max_requests = max_requests or settings.RATE_LIMIT_PER_MINUTE
        self.window = 60  # seconds
        self._local: dict[str, list[float]] = {}

    async def dispatch(self, request: Request, call_next):
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        # Skip health check & docs
        if request.url.path in ("/health", "/docs", "/redoc", "/openapi.json"):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        key = f"rate_limit:{client_ip}"

        is_limited = await self._check_redis(key) if get_redis() else self._check_local(key)

        if is_limited:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content=error_response(
                    code="RATE_LIMITED",
                    message="Too many requests. Please try again later.",
                ),
            )

        return await call_next(request)

    # ── Redis backend ────────────────────────────────────────────

    async def _check_redis(self, key: str) -> bool:
        r = get_redis()
        if r is None:
            return False
        try:
            current = await r.incr(key)
            if current == 1:
                await r.expire(key, self.window)
            return current > self.max_requests
        except Exception:
            return False

    # ── Local fallback ───────────────────────────────────────────

    def _check_local(self, key: str) -> bool:
        now = time.time()
        timestamps = self._local.setdefault(key, [])
        # Remove expired entries
        cutoff = now - self.window
        self._local[key] = [t for t in timestamps if t > cutoff]
        self._local[key].append(now)
        return len(self._local[key]) > self.max_requests
