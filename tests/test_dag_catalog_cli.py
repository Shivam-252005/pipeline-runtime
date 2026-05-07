from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def test_dag_catalog_cli_outputs_ops() -> None:
    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src") + ((os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else "")
    p = subprocess.run([sys.executable, "-m", "pipeline_runtime.cli", "dag", "catalog", "--pretty"], cwd=str(repo), text=True, capture_output=True, env=env)
    assert p.returncode == 0
    obj = json.loads(p.stdout)
    assert "ops" in obj
    assert any(x["name"] == "noop" for x in obj["ops"])

