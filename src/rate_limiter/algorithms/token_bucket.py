import time
from typing import Callable, Tuple
from ..limits import Rate
from ..storage.base import Storage

class TokenBucket:
    def __init__(self, storage: Storage, rate: Rate, now: Callable[[], float] = time.monotonic):
        self.storage = storage
        self.rate = Rate.parse(rate)
        self.now = now

    async def allow(self, key: str, tokens: float = 1.0) -> Tuple[bool, float, float]:
        """Returns (allowed, remaining, reset_seconds)."""
        now = self.now()
        async with await self.storage.lock(key):
            entry = await self.storage.get(key)
            if entry is None:
                available = self.rate.capacity
                last_ts = now
            else:
                available, last_ts = entry
                # refill
                elapsed = max(0.0, now - last_ts)
                refill = elapsed * self.rate.per_second
                available = min(self.rate.capacity, available + refill)
            allowed = available >= tokens
            if allowed:
                available -= tokens
            # persist
            await self.storage.set(key, (available, now))
        # seconds until bucket fully refilled (approx) or until 1 token is available when denied
        needed = 0.0 if allowed else (tokens - available)
        reset = needed / self.rate.per_second if self.rate.per_second > 0 else float('inf')
        remaining = max(0.0, available)
        return allowed, remaining, reset
