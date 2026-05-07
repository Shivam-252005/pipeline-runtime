from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..serialization import dumps_json, loads_json


@dataclass(frozen=True)
class RunRecord:
    run_id: str
    created_ms: int
    payload_in: dict[str, Any]
    payload_out: dict[str, Any]
    meta: dict[str, Any]


class RunHistory:
    """
    Simple SQLite-backed run history.

    This is meant for local experimentation and debugging.
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        con = sqlite3.connect(str(self.path))
        con.execute("PRAGMA journal_mode=WAL;")
        return con

    def _init_db(self) -> None:
        with self._connect() as con:
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS runs (
                  run_id TEXT PRIMARY KEY,
                  created_ms INTEGER NOT NULL,
                  payload_in TEXT NOT NULL,
                  payload_out TEXT NOT NULL,
                  meta TEXT NOT NULL
                )
                """
            )

    def add(self, rec: RunRecord) -> None:
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO runs(run_id, created_ms, payload_in, payload_out, meta) VALUES(?,?,?,?,?)",
                (
                    rec.run_id,
                    rec.created_ms,
                    dumps_json(rec.payload_in, pretty=False),
                    dumps_json(rec.payload_out, pretty=False),
                    dumps_json(rec.meta, pretty=False),
                ),
            )

    def get(self, run_id: str) -> RunRecord | None:
        with self._connect() as con:
            row = con.execute(
                "SELECT run_id, created_ms, payload_in, payload_out, meta FROM runs WHERE run_id=?",
                (run_id,),
            ).fetchone()
        if row is None:
            return None
        rid, created_ms, pin, pout, meta = row
        return RunRecord(
            run_id=str(rid),
            created_ms=int(created_ms),
            payload_in=loads_json(str(pin)),
            payload_out=loads_json(str(pout)),
            meta=loads_json(str(meta)),
        )

    def count(self) -> int:
        with self._connect() as con:
            (n,) = con.execute("SELECT COUNT(*) FROM runs").fetchone()
        return int(n)

