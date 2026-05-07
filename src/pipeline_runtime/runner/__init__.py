from __future__ import annotations

"""Batch and streaming runners.

The CLI includes a `run-batch` command that processes JSON Lines. The library
also provides reusable components for:
- streaming readers/writers
- structured error capture (per-row issues)
- deterministic aggregate stats

These modules are intentionally dependency-free to keep the toolkit lightweight.
"""

from .batch_runner import BatchRunner, BatchRunnerConfig, BatchSummary, RowFailure, RowResult
from .stats import OnlineStats

__all__ = [
    "BatchRunner",
    "BatchRunnerConfig",
    "BatchSummary",
    "OnlineStats",
    "RowFailure",
    "RowResult",
]

