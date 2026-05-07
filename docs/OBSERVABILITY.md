## Observability

The toolkit provides minimal observability primitives:

- counters (`Metrics`)
- local spans (`Tracer`)
- Prometheus text exporter for counters
- an optional tiny HTTP server to expose `/metrics` and `/healthz`

These are intended for:

- deterministic tests
- local debugging
- CI and smoke checks

### Metrics

Counters are stored in memory and updated thread-safely:

```python
from pipeline_runtime.metrics import Metrics

m = Metrics()
m.inc("pipeline_runs_total")
m.inc("pipeline_runs_total")
assert m.get("pipeline_runs_total") == 2
```

Snapshot returns counters in stable order:

```python
for c in m.snapshot():
    print(c.name, c.value)
```

### Prometheus exporter

Export counters:

```python
from pipeline_runtime.metrics_prometheus import to_prometheus_text

text = to_prometheus_text(m)
print(text)
```

Notes:

- exporter outputs counters only (no gauges/histograms)
- names are sanitized into Prometheus-safe identifiers
- labels are not supported (keep it simple)

### Tracing

`Tracer` is a small in-process span recorder.

```python
from pipeline_runtime.telemetry import Tracer

t = Tracer()
with t.span("step", kind="demo"):
    pass
print(t.spans())
```

Spans include:

- name
- start/end timestamps (ms)
- attributes (dict)
- derived duration

This tracer is intentionally non-distributed and not compatible with OpenTelemetry;
it exists to provide a lightweight building block for debugging and tests.

### HTTP server for /metrics

For local development, you can start a small metrics server:

```bash
pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000
```

Endpoints:

- `GET /healthz` -> JSON `{ "ok": true }`
- `GET /metrics` -> Prometheus text format

This server:

- is intentionally minimal (no auth, no TLS)
- is intended for local/dev environments only

If you need production-grade metrics, you should integrate the exported counters into your
existing observability stack or run behind an authenticated reverse proxy.

