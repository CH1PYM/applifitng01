from collections.abc import Hashable
from typing import Protocol

from cachetools import TTLCache


class Cache[K: Hashable, V](Protocol):
    """Async so a shared store (e.g. Redis) can replace the in-process one."""

    async def get(self, key: K) -> V | None: ...

    async def set(self, key: K, value: V) -> None: ...


class InMemoryTTLCache[K: Hashable, V]:
    """Per-process TTL cache. Each worker keeps its own copy."""

    def __init__(self, *, ttl_seconds: int, max_size: int) -> None:
        self._entries: TTLCache[K, V] = TTLCache(maxsize=max_size, ttl=ttl_seconds)

    async def get(self, key: K) -> V | None:
        return self._entries.get(key)

    async def set(self, key: K, value: V) -> None:
        self._entries[key] = value
