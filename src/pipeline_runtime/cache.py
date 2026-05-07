from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class _Entry:
    value: Any
    expires_at: float


class TTLCache:
    def __init__(self, ttl_sec: int) -> None:
        self.ttl_sec = ttl_sec
        self._data: dict[str, _Entry] = {}

    def get_or_set(self, key: str, fn: Callable[[], Any]) -> Any:
        now = time.time()
        entry = self._data.get(key)
        if entry is not None and entry.expires_at >= now:
            return entry.value
        value = fn()
        self._data[key] = _Entry(value=value, expires_at=now + self.ttl_sec)
        return value


_GLOBAL_BY_TTL: dict[int, TTLCache] = {}


def global_cache(ttl_sec: int) -> TTLCache:
    """Process-global cache bucketed by TTL.

    This makes caching effective across Pipeline instances created with the same TTL.
    """
    cache = _GLOBAL_BY_TTL.get(ttl_sec)
    if cache is None:
        cache = TTLCache(ttl_sec)
        _GLOBAL_BY_TTL[ttl_sec] = cache
    return cache

