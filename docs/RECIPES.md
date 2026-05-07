## Recipes

This page contains “recipes” — patterns you can combine to build practical transformations.

### Recipe: sanitize an inbound payload

Goal:

- normalize top-level keys
- cast key types
- remove sensitive keys
- redact nested secrets

CLI:

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{" X ":"2","token":"secret","user":{"password":"p"}}' \
  --cast x=int \
  --redact-path token \
  --redact-path user.password \
  --pretty
```

Library:

```python
from pipeline_runtime.registry import Registry
from pipeline_runtime.pipeline import Pipeline
from pipeline_runtime.config import load_config
from pipeline_runtime.processors.builtins import (
    normalize_payload_keys,
    cast_fields,
    drop_keys,
    redact_paths,
)

cfg = load_config(yaml_text="env: dev\ncache: {ttl_sec: 0}\nstrict: true\n")
r = Registry()
r.register("normalize", normalize_payload_keys(), priority=10)
r.register("cast", cast_fields({"x": "int"}), priority=20)
r.register("drop", drop_keys(["debug"]), priority=30)
r.register("redact", redact_paths(["token", "user.password"]), priority=40)

p = Pipeline(cfg, r)
print(p.run({" X ": "2", "token": "secret", "user": {"password": "p"}}))
```

### Recipe: strict vs non-strict behavior

Strictness controls whether processors raise structured errors or attempt best-effort behavior.

Strict config:

```yaml
strict: true
```

Non-strict config:

```yaml
strict: false
```

Example where strictness matters:

- `require_keys(["x"])` will raise in strict mode if `x` is missing.

### Recipe: create a projection output

If you want a payload that only includes a few fields, use `select_paths`.

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --payload '{"user":{"id":"u1","email":"a@b"},"token":"t"}' \
  --pretty
```

In the library:

```python
from pipeline_runtime.processors.builtins import select_paths
from pipeline_runtime.processors.base import ProcessorContext

proc = select_paths(["user.id", "$.user.email"])
out = proc({"user": {"id": "u1", "email": "a@b"}}, ProcessorContext(env="dev", strict=True))
```

### Recipe: config layering

Use `include:` for layered configuration files and `--set` for local overrides.

```bash
pipeline-runtime dump-config --config ./app.yml --set cache.ttl_sec=0
```

### Recipe: config-driven pipelines (processors list)

If you want to define processors in config, use `pipeline_spec.py`.

`pipeline.yml`:

```yaml
env: dev
cache: {ttl_sec: 0}
strict: true
processors:
  - op: normalize_keys
    priority: 10
    params: {lower: true, strip: true}
  - op: cast_fields
    priority: 20
    params:
      mapping: {x: int}
  - op: redact_paths
    priority: 30
    params:
      paths: ["token"]
```

Library:

```python
from pathlib import Path
from pipeline_runtime.pipeline import Pipeline
from pipeline_runtime.pipeline_spec import load_pipeline_spec, build_registry_from_spec

spec = load_pipeline_spec(Path("pipeline.yml"))
p = Pipeline(spec.cfg, build_registry_from_spec(spec))
print(p.run({"x": "2", "token": "t"}))
```

CLI:

If your config contains a `processors:` list, the CLI will attempt to build the registry from it automatically.

```bash
pipeline-runtime run --config ./pipeline.yml --payload '{"x":"2","token":"t"}' --pretty
```

### Recipe: batch processing with stable output

Use JSONL inputs and outputs to keep a stable, line-oriented record.

```bash
pipeline-runtime run-batch --config ./pipeline.yml --input in.jsonl --output out.jsonl --report
```

### Recipe: keep only a few keys

Top-level projection:

```python
from pipeline_runtime.processors.builtins import keep_keys
from pipeline_runtime.processors.base import ProcessorContext

out = keep_keys(["a", "c"])({"a": 1, "b": 2}, ProcessorContext(env="dev", strict=True))
assert out == {"a": 1}
```

### Recipe: local metrics endpoint

Start the server:

```bash
pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000
```

Query:

```bash
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/metrics
```

