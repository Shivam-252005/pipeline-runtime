from __future__ import annotations

import subprocess
import sys
import os
from pathlib import Path


def test_recipes_list_and_print() -> None:
    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src") + ((os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else "")
    p = subprocess.run([sys.executable, "-m", "pipeline_runtime.cli", "recipes"], cwd=str(repo), text=True, capture_output=True, env=env)
    assert p.returncode == 0
    names = [x for x in p.stdout.splitlines() if x.strip()]
    assert "basic-cleanup" in names

    p2 = subprocess.run(
        [sys.executable, "-m", "pipeline_runtime.cli", "recipes", "--name", "basic-cleanup"],
        cwd=str(repo),
        text=True,
        capture_output=True,
        env=env,
    )
    assert p2.returncode == 0
    assert "processors:" in p2.stdout

