from __future__ import annotations

from pathlib import Path

import pytest

from pipeline_runtime.integrations.security_logs.cloudtrail import CloudTrailError, cloudtrail_to_ocsf_like, parse_cloudtrail_json


def test_parse_cloudtrail_rejects_non_json() -> None:
    with pytest.raises(CloudTrailError):
        _ = parse_cloudtrail_json("not json")


def test_cloudtrail_fixture_normalizes_auth_events() -> None:
    repo = Path(__file__).resolve().parents[1]
    f = repo / "tests" / "fixtures" / "security" / "cloudtrail_auth.jsonl"
    lines = [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert len(lines) == 2

    out0 = cloudtrail_to_ocsf_like(parse_cloudtrail_json(lines[0]))
    assert out0["activity"] == "aws_console_login"
    assert out0["outcome"] == "success"
    assert out0["src_endpoint"]["ip"] == "203.0.113.10"

    out1 = cloudtrail_to_ocsf_like(parse_cloudtrail_json(lines[1]))
    assert out1["activity"] == "aws_assume_role"
    assert out1["class_name"] == "authorization"
    assert out1["metadata"]["role_arn"].endswith(":role/Admin")

