from __future__ import annotations

from pathlib import Path

import pytest

from pipeline_runtime.integrations.security_logs.zeek_tsv import ZeekTsvError, conn_to_ocsf_like, iter_zeek_conn_events


def test_iter_zeek_conn_events_requires_fields_header() -> None:
    with pytest.raises(ZeekTsvError):
        _ = list(iter_zeek_conn_events(["1\t2\t3"]))


def test_zeek_fixture_parses_and_maps() -> None:
    repo = Path(__file__).resolve().parents[1]
    f = repo / "tests" / "fixtures" / "security" / "zeek_conn.log"
    evs = list(iter_zeek_conn_events(f.read_text(encoding="utf-8").splitlines()))
    assert len(evs) == 2
    out = conn_to_ocsf_like(evs[0])
    assert out["activity"] == "zeek_conn"
    assert out["src_endpoint"]["ip"] == "10.0.0.10"
    assert out["dst_endpoint"]["port"] == 22

