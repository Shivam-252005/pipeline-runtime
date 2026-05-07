from __future__ import annotations

from pipeline_runtime.metrics import Metrics
from pipeline_runtime.metrics_prometheus import to_prometheus_text


def test_to_prometheus_text_renders_counters() -> None:
    m = Metrics()
    m.inc("pipeline_runs_total")
    m.inc("processor.run", by=2)
    text = to_prometheus_text(m)
    assert "# TYPE pipeline_runs_total counter" in text
    assert "pipeline_runs_total 1" in text
    # sanitized name
    assert "# TYPE processor_run counter" in text
    assert "processor_run 2" in text

