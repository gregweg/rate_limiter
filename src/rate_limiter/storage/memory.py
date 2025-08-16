import asyncio
import time
from typing import Optional, Tuple, Dict, Any
from .base import Storage

class InMemoryStorage(Storage):
    def __init__(self) -> None:
        self._data: Dict[str, Tuple[float, float]] = {}
        self._locks: Dict[str, asyncio.Lock] = {}
        self._global = asyncio.Lock()

    async def get(self, key: str) -> Optional[Tuple[float, float]]:
        return self._data.get(key)

    async def set(self, key: str, value: Tuple[float, float]) -> None:
        self._data[key] = value

    async def lock(self, key: str) -> Any:
        # ensure a lock per key
        async with self._global:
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
