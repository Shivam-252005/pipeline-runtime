## Architecture

`pipeline-runtime` is a configuration-driven, deterministic processing toolkit with two execution modes:

- **Linear pipeline**: a sequence of processors applied to a JSON object payload.
- **DAG pipeline**: a dependency graph of nodes (each node runs an operation) executed in topological order.

### Key components

- `config_pipeline_toolkit/config.py`
  - Parses YAML into `AppConfig`
  - Applies environment overrides using an `env_prefix` (default `SCC_`)
  - Performs lightweight validation and produces structured errors (`ValidationError`, `Issue`)

- `config_pipeline_toolkit/registry.py`
  - Stores processors by name with a priority
  - `chain()` returns processors sorted by priority (deterministic ordering)

- `config_pipeline_toolkit/pipeline.py`
  - Runs the processor chain on a dict payload
  - Computes a stable cache key that includes env + strict + payload
  - Optionally produces a `RunResult` report (timing + cache hit)

- `config_pipeline_toolkit/dag/*`
  - `serde.py` loads/stores a DAG spec from YAML/JSON
  - `build.py` and `validate.py` validate specs and build the runtime graph
  - `runner.py` executes nodes and collects per-node outputs
  - `ops.py` contains a small set of builtin operations

### Determinism strategy

- Payloads are treated as JSON-like mappings; stable serialization and stable hashing are used where caching or ordering matters.
- Registries and plugin discovery sort by stable keys (e.g., names) to avoid nondeterministic iteration.

### Error model

- Configuration and spec validation errors raise `ValidationError` with a list of `Issue` objects.
- DAG execution uses `DagError` for node-level failures, surfaced in CLI with a simple error message.

