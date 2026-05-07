from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable


@dataclass(frozen=True)
class Issue:
    path: tuple[str, ...]
    message: str
    code: str
    context: dict[str, Any] | None = None


class ValidationError(ValueError):
    def __init__(self, message: str, issues: Iterable[Issue]) -> None:
        super().__init__(message)
        self.issues = list(issues)


def format_path(path: tuple[str, ...]) -> str:
    if not path:
        return "<root>"
    return ".".join(path)

