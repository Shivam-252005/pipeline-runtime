from __future__ import annotations

import json

import pytest

from pipeline_runtime.integrations.security_logs.suricata_eve import SuricataEveError, eve_to_ocsf_like, parse_eve_json


def test_parse_eve_json_rejects_non_json() -> None:
    with pytest.raises(SuricataEveError):
        _ = parse_eve_json("not json")


def test_parse_eve_json_requires_object() -> None:
    with pytest.raises(SuricataEveError):
        _ = parse_eve_json(json.dumps([1, 2, 3]))


def test_eve_alert_maps_basic_fields() -> None:
    line = json.dumps(
        {
            "timestamp": "2026-05-07T10:00:00.000000+0000",
            "event_type": "alert",
            "src_ip": "10.0.0.10",
            "src_port": 12345,
            "dest_ip": "10.0.0.20",
            "dest_port": 22,
            "alert": {"signature": "ET SCAN Possible SSH Scan", "severity": 2, "category": "Attempted Information Leak"},
        }
    )
    ev = parse_eve_json(line)
    out = eve_to_ocsf_like(ev)
    assert out["class_name"] == "network"
    assert out["activity"] == "suricata_alert"
    assert "SSH Scan" in out["message"]
    assert out["src_endpoint"]["ip"] == "10.0.0.10"
    assert out["dst_endpoint"]["port"] == 22

