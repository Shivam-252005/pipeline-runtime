## Examples

This document contains a larger set of runnable examples. It’s meant as a reference when you want to copy/paste a working invocation quickly.

### Example: cast + redact

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{"x":"2","token":"secret"}' \
  --cast x=int \
  --redact-path token \
  --pretty
```

### Example: rename and drop nested fields

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{"user":{"id":"u1","email":"a@b"},"token":"t"}' \
  --rename-path user.email=user.contact.email \
  --drop-path user.id \
  --redact-path token \
  --pretty
```

### Example: enrich computed fields

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{"x":1,"y":2,"user_id":"u1"}' \
  --enrich sum="x + y" \
  --enrich user.id_copy="user_id" \
  --pretty
```

### Example: config includes

`base.yml`:

```yaml
env: prod
cache: {ttl_sec: 30}
strict: true
```

`app.yml`:

```yaml
include: ["./base.yml"]
cache: {ttl_sec: 0}
```

```bash
pipeline-runtime dump-config --config ./app.yml
```

### Example: config overrides

```bash
pipeline-runtime dump-config --config ./examples/config/basic.yml --set cache.ttl_sec=0
pipeline-runtime validate --config ./examples/config/basic.yml --set strict=false
```

### Example: run-batch JSONL

`in.jsonl`:

```jsonl
{"x":"1","token":"t1"}
{"x":"2","token":"t2"}
```

```bash
pipeline-runtime run-batch \
  --config ./examples/config/basic.yml \
  --input ./in.jsonl \
  --output ./out.jsonl \
  --report
```

### Example: benchmark

```bash
pipeline-runtime bench --config ./examples/config/basic.yml --payload '{"x": 1}' --iters 10000
```

### Example: DAG spec

```bash
pipeline-runtime dag validate --spec ./examples/dag/basic.yml
pipeline-runtime dag run --spec ./examples/dag/basic.yml --initial '{"x": 1}' --pretty
```

### Example: serve metrics

```bash
pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000
```

```bash
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/metrics
```

### Example: config-driven processors (library API)

Create `pipeline.yml`:

```yaml
env: dev
cache: {ttl_sec: 0}
strict: true
processors:
  - op: cast_fields
    priority: 10
    params:
      mapping: {x: int}
```

Then:

```python
from pathlib import Path
from pipeline_runtime.pipeline import Pipeline
from pipeline_runtime.pipeline_spec import build_registry_from_spec, load_pipeline_spec

spec = load_pipeline_spec(Path("pipeline.yml"))
p = Pipeline(spec.cfg, build_registry_from_spec(spec))
print(p.run({"x": "2"}))
```

