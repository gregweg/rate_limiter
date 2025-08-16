import time
from typing import Callable, Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from .limits import Rate
from .storage.memory import InMemoryStorage
from .algorithms.token_bucket import TokenBucket
from .algorithms.sliding_window import SlidingWindowCounter

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        rate: Rate = "10/s",
        algorithm: str = "token_bucket",
        key_func: Optional[Callable[[Request], str]] = None,
    ):
        super().__init__(app)
        self.rate = Rate.parse(rate)
        self.storage = InMemoryStorage()
        if algorithm == "token_bucket":
            self.algo = TokenBucket(self.storage, self.rate, now=time.monotonic)
        elif algorithm == "sliding_window":
            self.algo = SlidingWindowCounter(self.storage, self.rate, now=time.monotonic)
        else:
            raise ValueError("Unsupported algorithm")
        self.key_func = key_func or (lambda req: req.headers.get("x-api-key") or req.client.host)

    async def dispatch(self, request: Request, call_next):
        key = self.key_func(request)
        allowed, remaining, reset = await self.algo.allow(key, 1.0)
        if not allowed:
            response = Response(
                content="Too Many Requests",
                status_code=429,
                media_type="text/plain",
            )
            response.headers["Retry-After"] = f"{max(1, int(reset))}"
            response.headers["X-RateLimit-Limit"] = f"{self.rate.capacity}/{int(self.rate.interval)}s"
            response.headers["X-RateLimit-Remaining"] = f"{int(remaining)}"
            return response

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = f"{self.rate.capacity}/{int(self.rate.interval)}s"
        response.headers["X-RateLimit-Remaining"] = f"{int(remaining)}"
        return response
