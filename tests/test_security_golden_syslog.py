from __future__ import annotations

import json
from pathlib import Path

from pipeline_runtime.integrations.security_logs import normalize_syslog_event, parse_rfc3164


def test_golden_syslog_fixture_normalizes_stably() -> None:
    repo = Path(__file__).resolve().parents[1]
    f = repo / "tests" / "fixtures" / "security" / "syslog_auth.log"
    lines = [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    out = [normalize_syslog_event(parse_rfc3164(x)).to_dict() for x in lines]

    # Golden invariants (stable across time):
    assert out[0]["activity"] == "ssh_login_failed"
    assert out[0]["src_endpoint"]["ip"] == "1.2.3.4"
    assert out[1]["activity"] == "ssh_login_succeeded"
    assert out[2]["activity"] == "sudo_command"

    # Ensure JSON-serializable deterministic keys
    _ = json.dumps(out, sort_keys=True)

