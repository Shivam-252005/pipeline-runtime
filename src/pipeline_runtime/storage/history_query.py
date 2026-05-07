from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from ..serialization import loads_json
from .history import RunHistory, RunRecord


@dataclass(frozen=True)
class HistoryQuery:
    """Parameters for querying run history."""

    limit: int = 20
    newest_first: bool = True


class RunHistoryQuery(RunHistory):
    """Adds simple query helpers to RunHistory.

    This keeps SQLite usage encapsulated and avoids ORMs.
    """

    def list_runs(self, q: HistoryQuery | None = None) -> list[RunRecord]:
        q2 = q or HistoryQuery()
        limit = max(0, int(q2.limit))
        if limit == 0:
            return []
        order = "DESC" if q2.newest_first else "ASC"
        with self._connect() as con:
            rows = con.execute(
                f"SELECT run_id, created_ms, payload_in, payload_out, meta FROM runs ORDER BY created_ms {order} LIMIT ?",
                (limit,),
            ).fetchall()
        out: list[RunRecord] = []
        for rid, created_ms, pin, pout, meta in rows:
            out.append(
                RunRecord(
                    run_id=str(rid),
                    created_ms=int(created_ms),
                    payload_in=loads_json(str(pin)),
                    payload_out=loads_json(str(pout)),
                    meta=loads_json(str(meta)),
                )
            )
        return out

