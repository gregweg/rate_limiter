import asyncio
import pytest
from rate_limiter.limits import Rate
from rate_limiter.storage.memory import InMemoryStorage
from rate_limiter.algorithms.sliding_window import SlidingWindowCounter

class FakeClock:
    def __init__(self):
        self.t = 0.0
    def __call__(self):
        return self.t
    def advance(self, dt):
        self.t += dt

@pytest.mark.asyncio
async def test_sliding_window_basic():
    clk = FakeClock()
    storage = InMemoryStorage()
    sw = SlidingWindowCounter(storage, Rate.parse("3/s"), now=clk)

    for _ in range(3):
        ok, rem, reset = await sw.allow("u")
        assert ok
    ok, rem, reset = await sw.allow("u")
    assert not ok

    clk.advance(0.5)
    ok, rem, reset = await sw.allow("u")
    assert not ok

    clk.advance(0.5)
    ok, rem, reset = await sw.allow("u")
    assert ok
