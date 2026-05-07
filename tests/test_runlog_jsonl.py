from __future__ import annotations

from pathlib import Path

from pipeline_runtime.storage.runlog import JsonlRunHistory


def test_jsonl_run_history_add_and_iter(tmp_path: Path) -> None:
    p = tmp_path / "runs.jsonl"
    h = JsonlRunHistory(p)
    rec = h.add(payload_in={"x": 1}, payload_out={"x": 2}, meta={"env": "dev"}, run_id="r1", created_ms=123)
    assert rec.run_id == "r1"

    recs = list(h.iter())
    assert len(recs) == 1
    assert recs[0].payload_out == {"x": 2}


def test_jsonl_run_history_tail(tmp_path: Path) -> None:
    p = tmp_path / "runs.jsonl"
    h = JsonlRunHistory(p)
    h.add(payload_in={}, payload_out={"n": 1}, meta={}, run_id="a", created_ms=1)
    h.add(payload_in={}, payload_out={"n": 2}, meta={}, run_id="b", created_ms=2)
    assert [r.run_id for r in h.tail(1)] == ["b"]

