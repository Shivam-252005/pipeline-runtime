from __future__ import annotations

from pathlib import Path

import pytest

from pipeline_runtime.integrations.security_logs.windows_security import (
    WindowsSecurityEventError,
    parse_windows_security_event_json,
    windows_to_ocsf_like,
)


def test_parse_windows_security_event_json_rejects_non_json() -> None:
    with pytest.raises(WindowsSecurityEventError):
        _ = parse_windows_security_event_json("not json")


def test_windows_fixture_parses_and_normalizes() -> None:
    repo = Path(__file__).resolve().parents[1]
    f = repo / "tests" / "fixtures" / "security" / "windows_security_events.jsonl"
    lines = [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert len(lines) == 2

    ev0 = parse_windows_security_event_json(lines[0])
    out0 = windows_to_ocsf_like(ev0)
    assert out0["activity"] == "windows_logon_failed"
    assert out0["outcome"] == "failure"
    assert out0["actor"]["user"] == "bob"

    ev1 = parse_windows_security_event_json(lines[1])
    out1 = windows_to_ocsf_like(ev1)
    assert out1["activity"] == "windows_logon_succeeded"
    assert out1["outcome"] == "success"
    assert out1["actor"]["user"] == "alice"

