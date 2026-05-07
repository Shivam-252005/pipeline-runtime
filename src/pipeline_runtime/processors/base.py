from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Protocol


@dataclass(frozen=True)
class ProcessorContext:
    env: str
    strict: bool


class ProcessorV2(Protocol):
    def __call__(self, payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]: ...


class LegacyProcessor(Protocol):
    def __call__(self, payload: dict[str, Any]) -> dict[str, Any]: ...


Processor = ProcessorV2

