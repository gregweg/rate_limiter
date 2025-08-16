from typing import Optional, Tuple, Any
import asyncio
import time
try:
    from redis.asyncio import Redis
except Exception:  # pragma: no cover
    Redis = None  # type: ignore

from .base import Storage

class RedisStorage(Storage):
    def __init__(self, client: "Redis") -> None:
        if client is None:
            raise RuntimeError("redis client is required. Install redis>=5.")
        self.client = client
        self._locks = {}

    async def get(self, key: str) -> Optional[Tuple[float, float]]:
        value = await self.client.get(key)
        if value is None:
            return None
        tokens, last_ts = map(float, value.decode().split(","))
        return tokens, last_ts

    async def set(self, key: str, value: Tuple[float, float]) -> None:
        tokens, last_ts = value
        await self.client.set(key, f"{tokens},{last_ts}")

    async def lock(self, key: str) -> Any:
        # naive per-process lock; for true distributed locking, use Redlock.
        lock = self._locks.get(key)
        if lock is None:
            lock = asyncio.Lock()
            self._locks[key] = lock
        return _AsyncLockCtx(lock)

class _AsyncLockCtx:
    def __init__(self, lock: asyncio.Lock) -> None:
        self._lock = lock
    async def __aenter__(self):
        await self._lock.acquire()
        return None
    async def __aexit__(self, exc_type, exc, tb):
        self._lock.release()
        return False
