import abc
from typing import Optional, Tuple, Any

class Storage(abc.ABC):
    """Abstract storage for counters/tokens.

    Implementations SHOULD be safe for asyncio concurrency.
    Values stored per key for token bucket: (tokens: float, last_ts: float).
    """
    @abc.abstractmethod
    async def get(self, key: str) -> Optional[Tuple[float, float]]:
        ...

    @abc.abstractmethod
    async def set(self, key: str, value: Tuple[float, float]) -> None:
        ...

    @abc.abstractmethod
    async def lock(self, key: str) -> Any:
        """An async context manager providing mutual exclusion on a key."""
        ...
