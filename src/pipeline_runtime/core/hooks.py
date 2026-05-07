from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable

from .types import JsonObject


class HookEvent(str, Enum):
    BEFORE_RUN = "before_run"
    AFTER_RUN = "after_run"
    ON_ERROR = "on_error"


Hook = Callable[[HookEvent, JsonObject, dict[str, Any]], None]


@dataclass
class HookManager:
    _hooks: list[Hook]

    def __init__(self) -> None:
        self._hooks = []

    def add(self, hook: Hook) -> None:
        self._hooks.append(hook)

    def emit(self, event: HookEvent, payload: JsonObject, meta: dict[str, Any] | None = None) -> None:
        m = dict(meta or {})
        for h in list(self._hooks):
            h(event, payload, m)

