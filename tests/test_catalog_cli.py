from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def test_catalog_cli_outputs_processors() -> None:
    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src") + ((os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else "")
    p = subprocess.run([sys.executable, "-m", "pipeline_runtime.cli", "catalog"], cwd=str(repo), text=True, capture_output=True, env=env)
    assert p.returncode == 0
    obj = json.loads(p.stdout)
    assert "processors" in obj
    assert any(x["name"] == "require_keys" for x in obj["processors"])

