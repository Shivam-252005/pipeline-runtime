from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class RunStats:
    processors_ran: int
    cache_hit: bool
    duration_ms: int


@dataclass(frozen=True)
class RunResult:
    """Result of a pipeline run, useful for CLI/debugging."""

    payload_in: dict[str, Any]
    payload_out: dict[str, Any]
    stats: RunStats
    warnings: list[str] = field(default_factory=list)

