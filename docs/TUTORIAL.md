## Tutorial

This tutorial walks through an end-to-end setup:

- write a layered config
- run a single payload
- run a batch (JSONL)
- validate configuration
- use processor flags
- use the DAG engine
- export metrics

The goal is to be copy/paste-friendly and highlight the “happy path”.

### 1) Create a base config

Create `base.yml`:

```yaml
env: dev
cache:
  ttl_sec: 0
strict: true
```

Validate it:

```bash
pipeline-runtime validate --config ./base.yml
```

### 2) Add an app config that includes the base

Create `app.yml`:

```yaml
include: ["./base.yml"]
env: staging
```

Dump the merged config:

```bash
pipeline-runtime dump-config --config ./app.yml
```

### 3) Run a payload

```bash
pipeline-runtime run --config ./app.yml --payload '{"x": "2", "token": "t"}' --pretty
```

At this point, the pipeline has no processors registered by default, so the output matches the input.

### 4) Add processor flags

Cast and redact:

```bash
pipeline-runtime run \
  --config ./app.yml \
  --payload '{"x": "2", "token": "t"}' \
  --cast x=int \
  --redact-path token \
  --pretty
```

Expected output:

```json
{
  "token": "***",
  "x": 2
}
```

Rename and drop nested paths:

```bash
pipeline-runtime run \
  --config ./app.yml \
  --payload '{"user": {"id": "u1", "email": "a@b"}}' \
  --rename-path user.email=user.contact.email \
  --drop-path user.id \
  --pretty
```

Enrich with expressions:

```bash
pipeline-runtime run \
  --config ./app.yml \
  --payload '{"x": 1, "y": 2, "user_id": "u1"}' \
  --enrich sum="x + y" \
  --enrich user.id_copy="user_id" \
  --pretty
```

### 5) Run a batch (JSONL)

Create `in.jsonl`:

```jsonl
{"x": 1}
{"x": 2}
{"x": 3}
```

Run:

```bash
pipeline-runtime run-batch \
  --config ./app.yml \
  --input ./in.jsonl \
  --output ./out.jsonl \
  --report
```

Inspect `out.jsonl`:

```bash
python - <<'PY'
from pathlib import Path
print(Path("out.jsonl").read_text(encoding="utf-8"))
PY
```

### 6) Benchmark

```bash
pipeline-runtime bench --config ./app.yml --payload '{"x": 1}' --iters 5000
```

### 7) DAG engine

Create `dag.yml`:

```yaml
version: 1
nodes:
  - id: init
    deps: []
    op: noop
    params: {}
  - id: add_one
    deps: [init]
    op: merge
    params:
      extra: {one: 1}
  - id: sum
    deps: [add_one]
    op: add
    params:
      a: x
      b: one
      out: x2
```

Validate:

```bash
pipeline-runtime dag validate --spec ./dag.yml
```

Run:

```bash
pipeline-runtime dag run --spec ./dag.yml --initial '{"x": 1}' --pretty
```

Plan:

```bash
pipeline-runtime dag plan --spec ./dag.yml
```

### 8) Metrics export

The core metrics registry can be exported to Prometheus text format:

```python
from pipeline_runtime.metrics import Metrics
from pipeline_runtime.metrics_prometheus import to_prometheus_text

m = Metrics()
m.inc("pipeline_runs_total")
print(to_prometheus_text(m))
```

### 9) Serving /metrics locally

Start the server:

```bash
pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000
```

Then query:

```bash
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/metrics
```

### 10) Next steps

- For config-driven pipelines, see `docs/PIPELINE_SPEC.md` and `pipeline_spec.py`.
- For plugin processors, see `docs/PLUGINS.md`.
- For a complete module map, see `docs/REFERENCE.md`.

