from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src") + ((os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else "")
    return subprocess.run([sys.executable, "-m", "pipeline_runtime.cli", *args], cwd=str(repo), text=True, capture_output=True, env=env)


def test_validate_payload_ok(tmp_path: Path) -> None:
    schema = tmp_path / "schema.yml"
    schema.write_text(
        """
type: object
allow_extra: false
fields:
  - name: x
    type: int
    required: true
""".lstrip(),
        encoding="utf-8",
    )
    p = _run(["validate-payload", "--schema", str(schema), "--payload", '{"x": 1}'])
    assert p.returncode == 0
    assert p.stdout.strip() == "ok"


def test_validate_jsonl_reports_errors(tmp_path: Path) -> None:
    schema = tmp_path / "schema.yml"
    schema.write_text(
        """
type: object
allow_extra: false
fields:
  - name: x
    type: int
    required: true
""".lstrip(),
        encoding="utf-8",
    )
    j = tmp_path / "in.jsonl"
    j.write_text('{"x": 1}\n{"x": "bad"}\n', encoding="utf-8")
    p = _run(["validate-jsonl", "--schema", str(schema), "--input", str(j)])
    assert p.returncode == 0
    out = json.loads(p.stdout)
    assert out["rows"] == 2
    assert out["errors"] == 1

