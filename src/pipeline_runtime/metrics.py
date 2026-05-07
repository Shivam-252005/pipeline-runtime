from __future__ import annotations

from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class Counter:
    name: str
    value: int


class Metrics:
    """A tiny metrics registry with thread-safe counters."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._counters: dict[str, int] = {}

    def inc(self, name: str, *, by: int = 1) -> None:
        if by < 0:
            raise ValueError("by must be non-negative")
        with self._lock:
            self._counters[name] = self._counters.get(name, 0) + by

    def get(self, name: str) -> int:
        with self._lock:
            return int(self._counters.get(name, 0))

    def snapshot(self) -> list[Counter]:
        with self._lock:
            items = sorted(self._counters.items())
        return [Counter(name=k, value=v) for k, v in items]

