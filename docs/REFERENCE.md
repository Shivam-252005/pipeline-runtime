## Reference

This reference is a compact description of key modules and public entrypoints.

### Package layout

- `config_pipeline_toolkit/config.py`
  - `load_config(yaml_text: str, env_prefix: str = "SCC_") -> AppConfig`
  - Validates and merges YAML + environment variable overrides.

- `config_pipeline_toolkit/config_sources.py`
  - `sources_from_path(path: Path) -> list[ConfigSource]` (supports `include`)
  - `overrides_from_kv(["a.b=1", ...]) -> dict`
  - `load_from_path(path, overrides=...) -> AppConfig`

- `config_pipeline_toolkit/pipeline.py`
  - `Pipeline(cfg, registry)`
  - `.run(payload)` -> output payload
  - `.run_with_report(payload)` -> `RunResult` (timing + cache hit)

- `config_pipeline_toolkit/pipeline_spec.py`
  - `load_pipeline_spec(path, overrides=...) -> PipelineSpec`
  - `build_registry_from_spec(spec) -> Registry`
  - Implements a config-driven `processors:` list for common built-in operations.

- `config_pipeline_toolkit/registry.py`
  - `Registry.register(name, fn, priority=...)`
  - Supports both legacy and v2 processors.

- `config_pipeline_toolkit/processors/builtins.py`
  - `require_keys`
  - `cast_fields`
  - `drop_paths`
  - `rename_paths`
  - `redact_paths`
  - `enrich_expressions`
  - `schema_validate`

- `config_pipeline_toolkit/dag/*`
  - YAML/JSON spec loading and validation
  - built-in ops, including `expr` using the internal expression language

- `config_pipeline_toolkit/storage/*`
  - `RunHistory`: SQLite-backed run history
  - `JsonlRunHistory`: JSONL run history
  - `JsonlReader` / `JsonlWriter`: low-level JSONL utilities

- `config_pipeline_toolkit/metrics.py`
  - `Metrics` counters
  - `metrics_prometheus.to_prometheus_text` exporter

### CLI commands

All commands are under the `pipeline-runtime` console script.

#### `run`

Run a pipeline once on a JSON payload:

```bash
pipeline-runtime run --config c.yml --payload '{"x": 1}'
```

Common flags:

- `--pretty`: pretty JSON output
- `--report`: print textual report + JSON report
- `--set key=value`: override config values

Built-in processor flags (lightweight, composable):

- `--require-key KEY`
- `--drop-path PATH`
- `--rename-path SRC=DST`
- `--redact-path PATH`
- `--cast PATH=TYPE`
- `--enrich PATH=EXPR`

#### `validate`

Validate a config:

```bash
pipeline-runtime validate --config c.yml
```

#### `dump-config`

Print merged config (includes + overrides + env):

```bash
pipeline-runtime dump-config --config c.yml
pipeline-runtime dump-config --config c.yml --format json --pretty
```

#### `schema`

Print the JSON schema describing config fields:

```bash
pipeline-runtime schema --pretty
```

#### `run-batch`

Process a JSONL file:

```bash
pipeline-runtime run-batch --config c.yml --input in.jsonl --output out.jsonl --report
```

#### `bench`

Micro-benchmark:

```bash
pipeline-runtime bench --config c.yml --payload '{"x": 1}' --iters 5000
```

#### `dag ...`

Validate, run, or plan execution order for a DAG spec:

```bash
pipeline-runtime dag validate --spec dag.yml
pipeline-runtime dag run --spec dag.yml --initial '{"x": 1}'
pipeline-runtime dag plan --spec dag.yml
```

