## Pipeline spec

In addition to the minimal `AppConfig` keys (`env`, `cache.ttl_sec`, `strict`),
the toolkit supports an optional `processors:` list in the same YAML file.

This allows a **configuration-driven pipeline** without requiring custom Python code.

### Example

```yaml
env: dev
cache:
  ttl_sec: 0
strict: true

processors:
  - op: cast_fields
    name: cast_numbers
    priority: 10
    params:
      mapping:
        x: int

  - op: redact_paths
    priority: 20
    params:
      paths: ["token"]
      replacement: "***"
```

### Supported processor ops

- `require_keys`:
  - params: `{keys: [str, ...]}`
- `add_field`:
  - params: `{name: str, value: any}`
- `drop_field`:
  - params: `{name: str}`
- `rename_field`:
  - params: `{old: str, new: str}`
- `drop_paths`:
  - params: `{paths: [path, ...]}`
- `rename_paths`:
  - params: `{mapping: {src: dst, ...}}`
- `select_paths`:
  - params: `{paths: [path, ...], strict?: bool}`
- `normalize_keys`:
  - params: `{lower?: bool, strip?: bool}`
- `cast_fields`:
  - params: `{mapping: {path: type, ...}, strict?: bool}`
  - type: `int|float|str|bool`
- `redact_paths`:
  - params: `{paths: [path, ...], replacement?: any}`
- `enrich`:
  - params: `{mapping: {path: expr, ...}, strict?: bool}`
- `schema_validate`:
  - params: `{schema: {allow_extra?: bool, fields: [...]}, allow_extra?: bool}`

### Loading and building

Use:

- `pipeline_runtime.pipeline_spec.load_pipeline_spec(path, overrides=...)`
- `pipeline_runtime.pipeline_spec.build_registry_from_spec(spec)`

The CLI may evolve to support this spec directly; the library API is the stable entry point.

