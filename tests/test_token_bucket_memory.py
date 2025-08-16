import asyncio
import time
import pytest
from rate_limiter.limits import Rate
from rate_limiter.storage.memory import InMemoryStorage
from rate_limiter.algorithms.token_bucket import TokenBucket

class FakeClock:
    def __init__(self):
        self.t = 0.0
    def __call__(self):
        return self.t
    def advance(self, dt):
        self.t += dt

@pytest.mark.asyncio
async def test_token_bucket_allows_and_refills():
    clk = FakeClock()
    storage = InMemoryStorage()
    tb = TokenBucket(storage, Rate.parse("2/s"), now=clk)

    ok, rem, reset = await tb.allow("k")
    assert ok and int(rem) == 1
    ok, rem, reset = await tb.allow("k")
    assert ok and int(rem) == 0
    ok, rem, reset = await tb.allow("k")
    assert not ok

    clk.advance(0.5)
    ok, rem, reset = await tb.allow("k")
    # With 2/s, after 0.5s we’ve refilled 1 token, so this should pass.
    assert ok and int(rem) == 0

    clk.advance(0.5)
    ok, rem, reset = await tb.allow("k")
    assert ok
