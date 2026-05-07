from __future__ import annotations

import time

import pytest

from pipeline_runtime.metrics import Metrics
from pipeline_runtime.telemetry import Tracer


def test_metrics_counter_increment() -> None:
    m = Metrics()
    m.inc("a")
    m.inc("a", by=2)
    assert m.get("a") == 3


def test_metrics_snapshot_sorted() -> None:
    m = Metrics()
    m.inc("b")
    m.inc("a")
    snap = m.snapshot()
    assert [c.name for c in snap] == ["a", "b"]


def test_metrics_rejects_negative_increment() -> None:
    m = Metrics()
    with pytest.raises(ValueError):
        m.inc("a", by=-1)


def test_tracer_records_spans() -> None:
    t = Tracer()
    with t.span("work", kind="unit"):
        time.sleep(0.001)
    spans = t.spans()
    assert len(spans) == 1
    assert spans[0].name == "work"
    assert spans[0].attributes["kind"] == "unit"
    assert spans[0].duration_ms >= 0


def test_tracer_marks_errors() -> None:
    t = Tracer()
    with pytest.raises(RuntimeError):
        with t.span("boom"):
            raise RuntimeError("x")
    s = t.spans()[0]
    assert s.attributes["error"] is True
    assert s.attributes["error_type"] == "RuntimeError"

