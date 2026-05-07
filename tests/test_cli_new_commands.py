from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src") + (
        (os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else ""
    )
    return subprocess.run([sys.executable, "-m", "pipeline_runtime.cli", *args], cwd=str(cwd), text=True, capture_output=True, env=env)


def test_cli_schema_outputs_json(tmp_path: Path) -> None:
    # Just ensure it runs and emits JSON.
    p = _run(["schema", "--pretty"], cwd=Path(__file__).resolve().parents[1])
    assert p.returncode == 0
    obj = json.loads(p.stdout)
    assert obj["title"] == "AppConfig"


def test_cli_dump_config_yaml(tmp_path: Path) -> None:
    repo = Path(__file__).resolve().parents[1]
    cfg = tmp_path / "c.yml"
    cfg.write_text("env: dev\ncache: {ttl_sec: 0}\nstrict: true\n", encoding="utf-8")
    p = _run(["dump-config", "--config", str(cfg)], cwd=repo)
    assert p.returncode == 0
    assert "env:" in p.stdout


def test_cli_run_with_builtin_flags(tmp_path: Path) -> None:
    repo = Path(__file__).resolve().parents[1]
    cfg = tmp_path / "c.yml"
    cfg.write_text("env: dev\ncache: {ttl_sec: 0}\nstrict: true\n", encoding="utf-8")
    p = _run(
        [
            "run",
            "--config",
            str(cfg),
            "--payload",
            '{"x": "2", "token": "t"}',
            "--cast",
            "x=int",
            "--redact-path",
            "token",
        ],
        cwd=repo,
    )
    assert p.returncode == 0
    out = json.loads(p.stdout)
    assert out["x"] == 2
    assert out["token"] == "***"


def test_cli_run_uses_processors_from_config_when_present(tmp_path: Path) -> None:
    repo = Path(__file__).resolve().parents[1]
    cfg = tmp_path / "p.yml"
    cfg.write_text(
        """
env: dev
cache: {ttl_sec: 0}
strict: true
processors:
  - op: cast_fields
    priority: 10
    params:
      mapping: {x: int}
""".lstrip(),
        encoding="utf-8",
    )
    p = _run(["run", "--config", str(cfg), "--payload", '{"x":"2"}'], cwd=repo)
    assert p.returncode == 0
    assert json.loads(p.stdout)["x"] == 2

