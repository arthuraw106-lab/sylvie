"""Shared rate limiter"""

import time
from collections import defaultdict

from fastapi import HTTPException, Request, status
from shared.config import settings
from starlette.middleware.base import BaseHTTPMiddleware


class TokenBucket:
    def __init__(self, rate: int, burst: int):
        self.rate = rate  # tokens per second
        self.burst = burst  # max tokens
        self.tokens = burst
        self.last_update = time.monotonic()

    def consume(self, tokens: int = 1) -> bool:
        now = time.monotonic()
        elapsed = now - self.last_update
        self.tokens = min(self.burst, self.tokens + elapsed * self.rate)
        self.last_update = now

        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, rate: int = None, burst: int = None):
        super().__init__(app)
        self.rate = rate or settings.RATE_LIMIT_RPS
        self.burst = burst or settings.RATE_LIMIT_BURST
        self.buckets: dict[str, TokenBucket] = defaultdict(
            lambda: TokenBucket(self.rate, self.burst),
        )

    def get_client_key(self, request: Request) -> str:
        # Use user ID if authenticated, otherwise IP
        if hasattr(request.state, "user_id"):
            return f"user:{request.state.user_id}"
        forwarded = request.headers.get("X-Forwarded-For")
        ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
        return f"ip:{ip}"

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/metrics"]:
            return await call_next(request)

        key = self.get_client_key(request)
        bucket = self.buckets[key]

        if not bucket.consume():
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={"Retry-After": "1"},
            )

        return await call_next(request)


async def rate_limiter(request: Request, call_next):
    """Function-based rate limiter for simpler integration"""
    middleware = RateLimitMiddleware(None)
    key = middleware.get_client_key(request)
    bucket = middleware.buckets[key]

    if not bucket.consume():
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers={"Retry-After": "1"},
        )

    return await call_next(request)
