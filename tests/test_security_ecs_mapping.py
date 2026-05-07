from __future__ import annotations

from pipeline_runtime.integrations.security_logs import normalize_syslog_event, parse_rfc3164, to_ecs


def test_to_ecs_maps_common_fields() -> None:
    line = "May  7 01:23:45 host1 sshd[1234]: Failed password for invalid user admin from 1.2.3.4 port 2222 ssh2"
    norm = normalize_syslog_event(parse_rfc3164(line)).to_dict()
    ecs = to_ecs(norm)
    assert ecs["host"]["name"] == "host1"
    assert ecs["service"]["name"] == "sshd"
    assert ecs["source"]["ip"] == "1.2.3.4"
    assert ecs["destination"]["port"] == 22
    assert ecs["event"]["outcome"] == "failure"

