from __future__ import annotations

import time
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any, Iterable, Iterator

from .history import RunRecord
from .jsonl import JsonlReader, JsonlWriter


class JsonlRunHistory:
    """Append-only run history stored as JSONL.

    This is complementary to the SQLite `RunHistory` and is useful when you want
    a simple file that can be inspected or streamed.
    """

    def __init__(self, path: Path) -> None:
        self.path = path

    def add(
        self,
        *,
        payload_in: dict[str, Any],
        payload_out: dict[str, Any],
        meta: dict[str, Any] | None = None,
        run_id: str | None = None,
        created_ms: int | None = None,
    ) -> RunRecord:
        rid = run_id or uuid.uuid4().hex
        created = int(time.time() * 1000) if created_ms is None else int(created_ms)
        rec = RunRecord(
            run_id=rid,
            created_ms=created,
            payload_in=dict(payload_in),
            payload_out=dict(payload_out),
            meta=dict(meta or {}),
        )
        JsonlWriter(self.path).append([asdict(rec)])
        return rec

    def iter(self) -> Iterator[RunRecord]:
        for row in JsonlReader(self.path).iter_rows():
            yield RunRecord(
                run_id=str(row["run_id"]),
                created_ms=int(row["created_ms"]),
                payload_in=dict(row["payload_in"]),
                payload_out=dict(row["payload_out"]),
                meta=dict(row["meta"]),
            )

    def tail(self, n: int = 10) -> list[RunRecord]:
        if n <= 0:
            return []
        buf: list[RunRecord] = []
        for rec in self.iter():
            buf.append(rec)
            if len(buf) > n:
                buf.pop(0)
        return buf

