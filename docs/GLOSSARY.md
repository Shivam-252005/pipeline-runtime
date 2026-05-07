## Glossary

### AppConfig

The minimal configuration object parsed from YAML + environment overrides:

- `env`
- `cache_ttl_sec`
- `strict`

### Cache

The pipeline can cache results based on:

- environment
- strictness
- payload content (stable hash)

This cache is designed for determinism and local speedups, not for distributed caching.

### Config layering

Combining multiple configuration sources:

- include files (`include:`)
- CLI overrides (`--set`)
- environment overrides (`SCC_...`)

The merge strategy is deep merge (nested keys can be overridden without duplication).

### Counter

An integer metric that only increases.

The `Metrics` registry stores counters by name.

### DAG

Directed Acyclic Graph. In this project:

- a DAG is specified by nodes with `deps`
- nodes execute in topological order
- each node runs a built-in op and produces an output

### Entry points

Python packaging feature for plugin discovery. Used here for processor plugins.

### Issue

Structured validation problem:

- `path`: tuple describing the location (e.g. `("cache","ttl_sec")`)
- `message`: human readable
- `kind`: stable identifier for tests and consumers

### JSONL

JSON Lines format: one JSON value per line. Used for batch input/output and run logs.

### Legacy processor

A callable with signature:

- `(payload) -> payload`

Legacy processors remain supported for backward compatibility.

### Processor

A callable that transforms payloads. v2 processors accept context:

- `(payload, ctx) -> payload`

### ProcessorContext

Runtime context passed to v2 processors:

- `env`
- `strict`

### Registry

Stores processors by name + priority. Execution order is deterministic:

- lower priority runs first

### Run record

Stored run artifact capturing:

- input payload
- output payload
- timestamp
- metadata

### Spec

In this repo:

- DAG spec: `version` + `nodes`
- pipeline spec: optional `processors:` list in YAML (see `pipeline_spec.py`)

### Strict mode

When `strict=true`, invalid inputs should fail fast with structured errors.

When `strict=false`, processors may continue with best-effort behavior.

### Tracer / Span

Local in-process tracing primitives:

- a span records start/end time and attributes
- tracer stores spans for debugging and tests

