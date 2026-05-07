## API overview

This document is a high-level overview of the library API, with “how to use it” examples.

### `AppConfig` and config loading

Load config from YAML text:

```python
from pipeline_runtime.config import load_config

cfg = load_config(yaml_text="env: dev\ncache: {ttl_sec: 0}\nstrict: true\n")
```

Layer config sources:

```python
from pathlib import Path
from pipeline_runtime.config_sources import load_from_path

cfg = load_from_path(Path("app.yml"), overrides={"cache": {"ttl_sec": 0}})
```

Parse CLI overrides:

```python
from pipeline_runtime.config_sources import overrides_from_kv

ov = overrides_from_kv(["cache.ttl_sec=0", "strict=false"])
```

### Registry and processors

Register processors:

```python
from pipeline_runtime.registry import Registry
from pipeline_runtime.processors.builtins import cast_fields, redact_paths

r = Registry()
r.register("cast", cast_fields({"x": "int"}), priority=10)
r.register("redact", redact_paths(["token"]), priority=20)
```

Legacy processors are still supported:

```python
def legacy(payload: dict) -> dict:
    out = dict(payload)
    out["legacy"] = True
    return out

r.register("legacy", legacy, priority=0)
```

### Pipeline

Create and run:

```python
from pipeline_runtime.pipeline import Pipeline

p = Pipeline(cfg, r)
out = p.run({"x": "2", "token": "t"})
```

Run with report:

```python
rr = p.run_with_report({"x": 1})
print(rr.stats.duration_ms)
```

### Pipeline spec (config-driven processors)

Load a spec from a config file and build a registry:

```python
from pathlib import Path
from pipeline_runtime.pipeline_spec import load_pipeline_spec, build_registry_from_spec

spec = load_pipeline_spec(Path("pipeline.yml"))
r = build_registry_from_spec(spec)
out = Pipeline(spec.cfg, r).run({"x": "2"})
```

See `docs/PIPELINE_SPEC.md` for the YAML format.

### DAG

Load a DAG spec and execute it:

```python
from pipeline_runtime.dag.serde import load_spec_yaml
from pipeline_runtime.dag.build import build_dag
from pipeline_runtime.dag.runner import DagRunner

spec = load_spec_yaml(\"\"\"\nversion: 1\nnodes: []\n\"\"\")
dag = build_dag(spec)
state = DagRunner(dag).run(initial={})
print(state.outputs)
```

### Storage

SQLite run history:

```python
from pathlib import Path
from pipeline_runtime.storage.history import RunHistory, RunRecord

h = RunHistory(Path("runs.sqlite"))
h.add(RunRecord(run_id="r1", created_ms=123, payload_in={}, payload_out={}, meta={}))
```

JSONL run logs:

```python
from pathlib import Path
from pipeline_runtime.storage.runlog import JsonlRunHistory

h = JsonlRunHistory(Path("runs.jsonl"))
h.add(payload_in={"x": 1}, payload_out={"x": 2})
```

### Metrics

```python
from pipeline_runtime.metrics import Metrics
from pipeline_runtime.metrics_prometheus import to_prometheus_text

m = Metrics()
m.inc("pipeline_runs_total")
print(to_prometheus_text(m))
```

### Tracing

```python
from pipeline_runtime.telemetry import Tracer

t = Tracer()
with t.span("step", kind="demo"):
    pass
print(t.spans())
```

### Local metrics server

```python
from pipeline_runtime.metrics import Metrics
from pipeline_runtime.server import MetricsHTTPServer, ServerConfig

m = Metrics()
m.inc("runs_total")
srv = MetricsHTTPServer(cfg=ServerConfig(host="127.0.0.1", port=8000), metrics=m)
srv.start_in_background()
```

