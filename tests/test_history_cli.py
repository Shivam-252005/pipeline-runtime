from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from pipeline_runtime.storage.history import RunHistory, RunRecord
from pipeline_runtime.storage.runlog import JsonlRunHistory


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src") + ((os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else "")
    return subprocess.run([sys.executable, "-m", "pipeline_runtime.cli", *args], cwd=str(repo), text=True, capture_output=True, env=env)


def test_history_count_get_list(tmp_path: Path) -> None:
    db = tmp_path / "runs.sqlite"
    h = RunHistory(db)
    h.add(RunRecord(run_id="r1", created_ms=1, payload_in={"x": 1}, payload_out={"x": 2}, meta={"env": "dev"}))

    p = _run(["history", "count", "--sqlite", str(db)])
    assert p.returncode == 0
    assert p.stdout.strip() == "1"

    p2 = _run(["history", "get", "--sqlite", str(db), "--run-id", "r1"])
    assert p2.returncode == 0
    obj = json.loads(p2.stdout)
    assert obj["run_id"] == "r1"

    p3 = _run(["history", "list", "--sqlite", str(db), "--limit", "10"])
    assert p3.returncode == 0
    rows = json.loads(p3.stdout)
    assert rows[0]["run_id"] == "r1"


def test_history_tail_jsonl(tmp_path: Path) -> None:
    p = tmp_path / "runs.jsonl"
    h = JsonlRunHistory(p)
    h.add(payload_in={"x": 1}, payload_out={"x": 2}, meta={"env": "dev"}, run_id="r1", created_ms=1)
    out = _run(["history", "tail-jsonl", "--jsonl", str(p), "--n", "1"])
    assert out.returncode == 0
    rows = json.loads(out.stdout)
    assert rows[0]["run_id"] == "r1"

