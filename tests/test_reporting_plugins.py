from __future__ import annotations

from pipeline_runtime.models import RunResult, RunStats
from pipeline_runtime.reporting import to_json, to_text


def test_reporting_text_contains_stats() -> None:
    rr = RunResult(payload_in={"a": 1}, payload_out={"a": 2}, stats=RunStats(processors_ran=1, cache_hit=False, duration_ms=5))
    t = to_text(rr)
    assert "processors_ran: 1" in t
    assert "cache_hit: false" in t


def test_reporting_json_is_valid() -> None:
    rr = RunResult(payload_in={"a": 1}, payload_out={"a": 2}, stats=RunStats(processors_ran=1, cache_hit=True, duration_ms=0))
    s = to_json(rr, pretty=False)
    assert s.strip().startswith("{")

