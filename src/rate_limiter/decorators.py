import asyncio
import functools
from typing import Callable, Optional, Awaitable, Any
from .limits import Rate
from .storage.memory import InMemoryStorage
from .algorithms.token_bucket import TokenBucket
from .algorithms.sliding_window import SlidingWindowCounter

class Limiter:
    def __init__(self, rate: Rate, algorithm: str = "token_bucket"):
        self.rate = Rate.parse(rate)
        self.storage = InMemoryStorage()
        if algorithm == "token_bucket":
            self.algo = TokenBucket(self.storage, self.rate)
        elif algorithm == "sliding_window":
            self.algo = SlidingWindowCounter(self.storage, self.rate)
        else:
            raise ValueError("algorithm must be 'token_bucket' or 'sliding_window'")

    async def check(self, key: str, cost: float = 1.0):
        return await self.algo.allow(key, cost)

def rate_limit(
    key_func: Callable[..., str],
    rate: Rate = "10/s",
    algorithm: str = "token_bucket",
    cost_func: Optional[Callable[..., float]] = None,
):
    """Function decorator for simple rate-limiting.

    Example:
        @rate_limit(lambda user_id, *args, **kwargs: f"user:{user_id}", "5/s")
        def expensive(user_id): ...
    """
    limiter = Limiter(rate=rate, algorithm=algorithm)

    def decorator(fn: Callable[..., Any]):
        if asyncio.iscoroutinefunction(fn):
            @functools.wraps(fn)
            async def async_wrapper(*args, **kwargs):
                key = key_func(*args, **kwargs)
                cost = cost_func(*args, **kwargs) if cost_func else 1.0
                allowed, remaining, reset = await limiter.check(key, cost)
                if not allowed:
                    raise RuntimeError("Rate limit exceeded")
                return await fn(*args, **kwargs)
            return async_wrapper
        else:
            @functools.wraps(fn)
            def sync_wrapper(*args, **kwargs):
                key = key_func(*args, **kwargs)
                cost = cost_func(*args, **kwargs) if cost_func else 1.0
                # run limiter in a loop
                loop = asyncio.new_event_loop()
                try:
                    asyncio.set_event_loop(loop)
                    allowed, remaining, reset = loop.run_until_complete(limiter.check(key, cost))
                finally:
                    loop.close()
                    asyncio.set_event_loop(None)
                if not allowed:
                    raise RuntimeError("Rate limit exceeded")
                return fn(*args, **kwargs)
            return sync_wrapper
    return decorator
