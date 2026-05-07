from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Span:
    name: str
    start_ms: int
    end_ms: int
    attributes: dict[str, Any]

    @property
    def duration_ms(self) -> int:
        return max(0, self.end_ms - self.start_ms)


class Tracer:
    """A tiny in-process tracer useful for debugging and tests."""

    def __init__(self) -> None:
        self._spans: list[Span] = []

    def spans(self) -> list[Span]:
        return list(self._spans)

    def record(self, name: str, *, start_ms: int, end_ms: int, attributes: dict[str, Any] | None = None) -> None:
        self._spans.append(
            Span(
                name=name,
                start_ms=start_ms,
                end_ms=end_ms,
                attributes=dict(attributes or {}),
            )
        )

    def span(self, name: str, **attributes: Any) -> "_SpanCtx":
        return _SpanCtx(self, name=name, attributes=attributes)


class _SpanCtx:
    def __init__(self, tracer: Tracer, *, name: str, attributes: dict[str, Any]) -> None:
        self._tracer = tracer
        self._name = name
        self._attributes = attributes
        self._start: int | None = None

    def __enter__(self) -> "_SpanCtx":
        self._start = int(time.time() * 1000)
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        end = int(time.time() * 1000)
        start = self._start if self._start is not None else end
        attrs = dict(self._attributes)
        if exc is not None:
            attrs.setdefault("error", True)
            attrs.setdefault("error_type", getattr(exc_type, "__name__", "Exception"))
        self._tracer.record(self._name, start_ms=start, end_ms=end, attributes=attrs)
        return False

