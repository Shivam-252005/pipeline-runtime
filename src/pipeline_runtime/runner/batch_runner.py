from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Iterator, Protocol

from ..errors import ValidationError
from ..metrics import Metrics
from ..storage.jsonl import JsonlReader, JsonlWriter
from .stats import OnlineStats


class RowProcessor(Protocol):
    def __call__(self, row: dict[str, Any]) -> dict[str, Any]: ...


@dataclass(frozen=True)
class BatchRunnerConfig:
    """Configuration for a batch run."""

    flush_every: int = 1000
    max_rows: int = 0  # 0 means unlimited
    capture_failures: bool = True


@dataclass(frozen=True)
class RowFailure:
    row_index: int
    error_type: str
    message: str


@dataclass(frozen=True)
class RowResult:
    row_index: int
    ok: bool
    output: dict[str, Any] | None = None
    failure: RowFailure | None = None
    duration_ms: int = 0


@dataclass(frozen=True)
class BatchSummary:
    rows_total: int
    rows_ok: int
    rows_failed: int
    durations_ms: dict[str, float | int]


class BatchRunner:
    """A small batch runner for JSONL.

    `Pipeline.run` is intentionally simple (single payload). `BatchRunner`
    provides reusable batching logic for:
    - file based processing
    - cheap latency stats
    - optional failure capture
    """

    def __init__(self, *, cfg: BatchRunnerConfig | None = None, metrics: Metrics | None = None) -> None:
        self.cfg = cfg or BatchRunnerConfig()
        self.metrics = metrics or Metrics()

    def iter_results(self, rows: Iterable[dict[str, Any]], fn: RowProcessor) -> Iterator[RowResult]:
        st = OnlineStats()
        total = 0
        for i, row in enumerate(rows):
            if self.cfg.max_rows > 0 and total >= self.cfg.max_rows:
                break
            total += 1
            t0 = time.perf_counter()
            try:
                out = fn(dict(row))
                ok = True
                failure = None
            except Exception as e:
                ok = False
                out = None
                failure = RowFailure(row_index=i, error_type=type(e).__name__, message=str(e))
            t1 = time.perf_counter()
            dur_ms = int((t1 - t0) * 1000)
            st.add(float(dur_ms))
            self.metrics.inc("batch_rows_total")
            if ok:
                self.metrics.inc("batch_rows_ok_total")
            else:
                self.metrics.inc("batch_rows_failed_total")
            yield RowResult(row_index=i, ok=ok, output=out, failure=failure, duration_ms=dur_ms)

    def run_jsonl(
        self,
        *,
        input_path: Any,
        output_path: Any,
        fn: RowProcessor,
    ) -> BatchSummary:
        """Run a JSONL file through `fn` and write outputs as JSONL."""
        input_p = input_path
        output_p = output_path
        ok = 0
        failed = 0
        durations = OnlineStats()
        buf: list[dict[str, Any]] = []

        for res in self.iter_results(JsonlReader(input_p).iter_rows(), fn):
            durations.add(float(res.duration_ms))
            if res.ok and res.output is not None:
                ok += 1
                buf.append(res.output)
            else:
                failed += 1
                if self.cfg.capture_failures and res.failure is not None:
                    self.metrics.inc("batch_failure_captured_total")
            if self.cfg.flush_every > 0 and len(buf) >= self.cfg.flush_every:
                JsonlWriter(output_p).append(buf)
                buf = []
        if buf:
            JsonlWriter(output_p).append(buf)

        total = ok + failed
        return BatchSummary(
            rows_total=total,
            rows_ok=ok,
            rows_failed=failed,
            durations_ms=durations.to_dict(),
        )

