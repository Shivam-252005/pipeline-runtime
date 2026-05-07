from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from pipeline_runtime.integrations.security_logs import normalize_syslog_event, parse_rfc3164


def test_parse_rfc3164_extracts_fields() -> None:
    line = "May  7 01:23:45 host1 sshd[1234]: Failed password for invalid user admin from 1.2.3.4 port 2222 ssh2"
    ev = parse_rfc3164(line)
    assert ev.host == "host1"
    assert ev.app == "sshd"
    assert ev.pid == 1234
    assert "Failed password" in ev.message


def test_parse_rfc3164_infers_year_near_boundary() -> None:
    # RFC3164 has no year; the parser infers based on "now" around year boundaries.
    from datetime import datetime, timezone

    line = "Dec 31 23:59:59 host1 sshd[1]: test"
    ev = parse_rfc3164(line, now=datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc))
    assert ev.timestamp is not None
    assert ev.timestamp.year == 2025


def test_normalize_syslog_classifies_ssh_failure() -> None:
    line = "May  7 01:23:45 host1 sshd[1234]: Failed password for invalid user admin from 1.2.3.4 port 2222 ssh2"
    ev = parse_rfc3164(line)
    out = normalize_syslog_event(ev).to_dict()
    assert out["class_name"] == "authentication"
    assert out["activity"] == "ssh_login_failed"
    assert out["outcome"] == "failure"
    assert out["src_endpoint"]["ip"] == "1.2.3.4"


def test_cli_security_normalize_syslog_runs() -> None:
    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src") + ((os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else "")
    line = "May  7 01:23:45 host1 sshd[1234]: Accepted password for alice from 10.0.0.1 port 22 ssh2"
    p = subprocess.run(
        [sys.executable, "-m", "pipeline_runtime.cli", "security", "normalize-syslog", "--line", line],
        cwd=str(repo),
        text=True,
        capture_output=True,
        env=env,
    )
    assert p.returncode == 0
    obj = json.loads(p.stdout)
    assert obj["activity"] == "ssh_login_succeeded"


def test_cli_security_normalize_syslog_file_strict_fails_on_errors(tmp_path: Path) -> None:
    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src") + ((os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else "")

    inp = tmp_path / "in.log"
    out = tmp_path / "out.jsonl"
    bad = tmp_path / "bad.log"
    inp.write_text(
        "\n".join(
            [
                "May  7 01:23:45 host1 sshd[1]: Accepted password for alice from 10.0.0.1 port 22 ssh2",
                "this is not syslog",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    p = subprocess.run(
        [
            sys.executable,
            "-m",
            "pipeline_runtime.cli",
            "security",
            "normalize-syslog-file",
            "--input",
            str(inp),
            "--output",
            str(out),
            "--strict",
            "--error-output",
            str(bad),
        ],
        cwd=str(repo),
        text=True,
        capture_output=True,
        env=env,
    )
    assert p.returncode != 0
    assert bad.read_text(encoding="utf-8").strip() == "this is not syslog"
