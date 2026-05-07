from __future__ import annotations

import time
from pathlib import Path

from pipeline_runtime.storage import JsonlWriter, RunHistory, RunRecord


def test_jsonl_writer_appends(tmp_path: Path) -> None:
    p = tmp_path / "runs.jsonl"
    w = JsonlWriter(p)
    w.append([{"a": 1}, {"b": 2}])
    text = p.read_text(encoding="utf-8").strip().splitlines()
    assert len(text) == 2


def test_run_history_roundtrip(tmp_path: Path) -> None:
    db = tmp_path / "runs.sqlite"
    h = RunHistory(db)
    rid = "r1"
    rec = RunRecord(run_id=rid, created_ms=int(time.time() * 1000), payload_in={"a": 1}, payload_out={"a": 2}, meta={"env": "dev"})
    h.add(rec)
    got = h.get(rid)
    assert got is not None
    assert got.run_id == rid
    assert got.payload_out["a"] == 2
    assert h.count() == 1

