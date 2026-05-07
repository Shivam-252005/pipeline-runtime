## Cookbook

This cookbook is a set of practical, copy/paste-friendly examples for using the CLI and the library.

### Install (editable) and run tests

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

### Quick CLI run

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{"x": "2", "token": "secret"}' \
  --cast x=int \
  --redact-path token \
  --pretty
```

### Dump the merged config

This is useful when you have layered configs with `include:` and CLI overrides.

```bash
pipeline-runtime dump-config --config ./examples/config/basic.yml
pipeline-runtime dump-config --config ./examples/config/basic.yml --set cache.ttl_sec=0
pipeline-runtime dump-config --config ./examples/config/basic.yml --format json --pretty
```

### Validate a config

```bash
pipeline-runtime validate --config ./examples/config/basic.yml
pipeline-runtime validate --config ./examples/config/basic.yml --set strict=false
```

### Config includes

Create two files:

`base.yml`

```yaml
env: prod
cache:
  ttl_sec: 30
strict: true
```

`app.yml`

```yaml
include: ["./base.yml"]
cache:
  ttl_sec: 0
```

Now `app.yml` inherits `env` + `strict` from `base.yml` but overrides `cache.ttl_sec`.

```bash
pipeline-runtime dump-config --config ./app.yml
```

### Selecting and renaming nested fields

Payload:

```json
{
  "user": {"id": "u1", "email": "a@b"},
  "token": "secret",
  "x": 1
}
```

Run:

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{"user":{"id":"u1","email":"a@b"},"token":"secret","x":1}' \
  --rename-path user.email=user.contact.email \
  --drop-path user.id \
  --redact-path token \
  --pretty
```

### Enriching payloads with expressions

The project contains a small expression language used by both the DAG `expr` op and
the `--enrich` CLI flag.

Example:

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{"x": 1, "y": 2, "user_id": "u1"}' \
  --enrich sum="x + y" \
  --enrich user.id_copy="user_id" \
  --pretty
```

### Run a DAG spec

```bash
pipeline-runtime dag validate --spec ./examples/dag/basic.yml
pipeline-runtime dag run --spec ./examples/dag/basic.yml --initial '{"x": 1}' --pretty
pipeline-runtime dag plan --spec ./examples/dag/basic.yml
```

### Run a batch from JSONL

Input file `in.jsonl`:

```jsonl
{"x": 1}
{"x": 2}
{"x": 3}
```

Run:

```bash
pipeline-runtime run-batch \
  --config ./examples/config/basic.yml \
  --input ./in.jsonl \
  --output ./out.jsonl \
  --report
```

### Benchmark a pipeline

```bash
pipeline-runtime bench \
  --config ./examples/config/basic.yml \
  --payload '{"x": 1}' \
  --iters 5000
```

### Library: build a registry of processors

```python
from __future__ import annotations

from pipeline_runtime import Pipeline, Registry
from pipeline_runtime.config import load_config
from pipeline_runtime.processors.builtins import cast_fields, redact_paths

cfg = load_config(yaml_text="env: dev\ncache: {ttl_sec: 0}\nstrict: true\n")
r = Registry()
r.register("cast", cast_fields({"x": "int"}), priority=10)
r.register("redact", redact_paths(["token"]), priority=20)

p = Pipeline(cfg, r)
print(p.run({"x": "2", "token": "secret"}))
```

### Library: export metrics in Prometheus format

The toolkit intentionally keeps its metrics registry tiny.

```python
from pipeline_runtime.metrics import Metrics
from pipeline_runtime.metrics_prometheus import to_prometheus_text

m = Metrics()
m.inc("pipeline_runs_total")
print(to_prometheus_text(m))
```

### Using JSONL run logs

```python
from pathlib import Path
from pipeline_runtime.storage.runlog import JsonlRunHistory

h = JsonlRunHistory(Path("runs.jsonl"))
h.add(payload_in={"x": 1}, payload_out={"x": 2}, meta={"env": "dev"})
for r in h.iter():
    print(r.run_id, r.created_ms)
```

