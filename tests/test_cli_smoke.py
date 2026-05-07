from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


# smoke


def test_cli_smoke(tmp_path: Path) -> None:
    cfg = tmp_path / 'cfg.yml'
    cfg.write_text('env: dev\ncache: {ttl_sec: 0}\nstrict: true\n', encoding='utf-8')

    cmd = [sys.executable, '-m', 'scripts.scc_cli', '--config', str(cfg), '--payload', '{"a": 1}']
    env = dict(os.environ)
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src") + (
        (os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else ""
    )
    out = subprocess.check_output(cmd, text=True, env=env)
    assert json.loads(out) == {'a': 1}
