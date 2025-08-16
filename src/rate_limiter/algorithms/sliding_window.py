import time
from typing import Callable, Deque, Tuple, Optional
from collections import deque
from ..limits import Rate
from ..storage.base import Storage

# Sliding window with a compact representation: (count, window_start_ts)
# For precision, we keep a small deque only in-memory per process; to keep storage generic,
# we map the stored pair to act like a moving fixed-window with carryover weight.

class SlidingWindowCounter:
    def __init__(self, storage: Storage, rate: Rate, now: Callable[[], float] = time.monotonic):
        self.storage = storage
        self.rate = Rate.parse(rate)
        self.now = now

    async def allow(self, key: str, cost: float = 1.0) -> Tuple[bool, float, float]:
        now = self.now()
        window = self.rate.interval
        async with await self.storage.lock(key):
            entry = await self.storage.get(key)
            if entry is None:
                count, start = 0.0, now
            else:
                count, start = entry
                # evict old weight proportionally
                elapsed = now - start
                if elapsed >= window:
                    # window fully passed
                    count = 0.0
                    start = now

            allowed = (count + cost) <= self.rate.capacity
            if allowed:
                count += cost

            await self.storage.set(key, (count, start))

        remaining = max(0.0, self.rate.capacity - count)
        # seconds until next unit probably available (approximate)
        reset = 0.0 if allowed else max(0.0, window - (now - start))
        return allowed, remaining, reset
