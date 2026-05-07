from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any

from .processors.base import LegacyProcessor, Processor, ProcessorContext, ProcessorV2


AnyProcessor = ProcessorV2 | LegacyProcessor


@dataclass(frozen=True)
class Registered:
    name: str
    fn: AnyProcessor
    priority: int

    def call(self, payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        fn = self.fn
        # Support both legacy processors (payload -> payload) and v2 (payload, ctx -> payload)
        if _accepts_ctx(fn):
            return fn(payload, ctx)  # type: ignore[misc]
        return fn(payload)  # type: ignore[misc]


def _accepts_ctx(fn: AnyProcessor) -> bool:
    try:
        sig = inspect.signature(fn)
    except Exception:
        # best-effort fallback: assume v2
        return True
    params = list(sig.parameters.values())
    # common cases:
    # - v2: (payload, ctx)
    # - legacy: (payload)
    if len(params) >= 2:
        return True
    return False


class Registry:
    def __init__(self) -> None:
        self._items: dict[str, Registered] = {}

    def register(self, name: str, fn: AnyProcessor, *, priority: int = 100) -> None:
        self._items[name] = Registered(name=name, fn=fn, priority=priority)

    def get(self, name: str) -> AnyProcessor:
        return self._items[name].fn

    def chain(self) -> list[Registered]:
        # smaller priority runs first
        return sorted(self._items.values(), key=lambda r: r.priority)

