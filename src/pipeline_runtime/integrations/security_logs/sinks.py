from __future__ import annotations

"""File sinks for security pipelines.

These sinks are intentionally local-first and dependency-free:
- JSONL sink for normalized events
- Splunk HEC payload JSONL sink (for later forwarding)
"""

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from ...storage.jsonl import JsonlWriter
from .hec import to_hec_event


@dataclass(frozen=True)
class SinkStats:
    wrote: int
    seconds: float


class JsonlSink:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    def write(self, rows: Iterable[dict[str, Any]]) -> SinkStats:
        t0 = time.perf_counter()
        buf = list(rows)
        JsonlWriter(self.path).append(buf)
        t1 = time.perf_counter()
        return SinkStats(wrote=len(buf), seconds=(t1 - t0))


class SplunkHecJsonlSink:
    """Write Splunk HEC envelopes as JSONL (offline forwarding)."""

    def __init__(
        self,
        path: Path,
        *,
        host: str,
        source: str = "pipeline-runtime",
        sourcetype: str = "pipeline_runtime:security",
        index: str | None = None,
    ) -> None:
        self.path = Path(path)
        self.host = str(host)
        self.source = str(source)
        self.sourcetype = str(sourcetype)
        self.index = index

    def write(self, rows: Iterable[dict[str, Any]]) -> SinkStats:
        t0 = time.perf_counter()
        buf: list[dict[str, Any]] = []
        for r in rows:
            hec = to_hec_event(r, host=self.host, source=self.source, sourcetype=self.sourcetype, index=self.index)
            buf.append(hec.to_dict())
        JsonlWriter(self.path).append(buf)
        t1 = time.perf_counter()
        return SinkStats(wrote=len(buf), seconds=(t1 - t0))

