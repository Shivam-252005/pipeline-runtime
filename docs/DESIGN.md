## Design notes

This project is a deliberately small toolkit intended to be **deterministic**, **testable**, and **easy to extend**.

### Determinism

Determinism is enforced by:

- stable ordering wherever iteration order would otherwise leak nondeterminism
- stable JSON serialization when required
- stable hashing for cache keys

When a behavior depends on ordering (e.g. registry execution), the ordering rule is explicit.

### Processor model

Processors transform a JSON-object payload.

Two processor signatures are supported:

- **Legacy**: `(payload) -> payload`
- **v2**: `(payload, ctx) -> payload`

`Registry` can host both. The pipeline always passes context, and legacy processors are invoked without it.

The design goal is a gradual migration path: existing processors stay valid while new processors can
opt into context (environment, strictness, and future runtime signals).

### Error model

Errors fall into a few buckets:

- **Validation errors**: structured `ValidationError` with `Issue` objects
- **Execution errors**: for executor-style higher level orchestration
- **DAG errors**: node-level failures wrapped in a simple `DagError`

For CLI use, errors are printed succinctly and exit codes should be stable:

- `0`: success
- `2`: user/config/spec error

### Config layering

Config parsing supports:

- YAML file as the base layer
- optional `include:` to layer other config files (loaded first)
- optional CLI overrides (`--set key=value`)
- optional environment overrides (handled in `load_config`)

The merge strategy is a **deep merge** so nested objects can be overridden without duplication.

### Plugins

Plugins are discovered via entry points. This approach is simple and reliable:

- packaging and dependency resolution are handled by Python tooling
- plugin ordering is deterministic (sorted)
- the host project doesn’t need to scan the filesystem for code

### Storage

Run history is supported via:

- SQLite (`RunHistory`) for query-like access and durability
- JSONL (`JsonlRunHistory`) for streaming and easy inspection

Both formats store:

- `payload_in`
- `payload_out`
- timestamps and metadata

### Observability

Observability is intentionally minimal:

- counters via `Metrics`
- local in-process spans via `Tracer`
- a Prometheus text exporter for counters

This is enough for local debugging and CI-level regression checks without dragging in heavy dependencies.

