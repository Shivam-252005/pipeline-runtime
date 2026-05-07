## Roadmap (detailed)

This roadmap is an extension of `docs/ROADMAP.md` with more concrete, implementation-oriented notes.

### Near term

#### 1) Config-driven pipelines in the CLI

The library supports `processors:` via `pipeline_spec.py`. A near-term improvement is to:

- document the spec in more detail
- add `pipeline-runtime run --use-spec` to force spec loading
- add `pipeline-runtime validate-spec` to validate processor specs without running
- improve error reporting when a processor spec is invalid (include index + path)

#### 2) Richer schema language for payload validation

The current payload schema parsing in `pipeline_spec.py` is intentionally minimal (supports `int` and `str`).

Next steps:

- add `float`, `bool`
- add constraints (min/max, regex for strings)
- add optional nested objects and arrays
- add an explicit “schema file” format

#### 3) Processor library expansion

Built-in processors are intentionally basic. A carefully curated expansion could include:

- `flatten` / `unflatten` for nested objects
- `map_values` for controlled coercions
- `default_paths` to populate missing values
- `validate_paths` to validate nested fields by type
- `dedupe_list` to deduplicate array values (if arrays are introduced in path syntax)

For each processor:

- add deterministic behavior guarantees
- add strict vs non-strict semantics
- add docs + examples + tests

### Medium term

#### 4) Labeled metrics

The current metrics exporter does not support labels. If labels are added:

- keep the internal storage model simple
- constrain label cardinality
- provide a stable naming scheme for metrics + labels

Potential metric names:

- `pipeline_runs_total`
- `pipeline_processor_runs_total` with label `processor="<name>"`
- `pipeline_errors_total` with label `kind="<kind>"`

#### 5) DAG op plugins

Today the DAG op registry is built-in only. A plugin layer could be added:

- entry point group `pipeline_runtime.dag_ops`
- each entry point returns an op function
- deterministic ordering by name

But this should be done cautiously to avoid complex dependency graphs and to keep the DAG engine easy to audit.

#### 6) End-to-end run history integration

Run history exists (SQLite + JSONL), but the pipeline currently leaves persistence to callers.

Possible improvements:

- add a pipeline wrapper that records runs automatically
- add `--history-sqlite` and `--history-jsonl` CLI flags
- add query commands:
  - `history count`
  - `history get --run-id ...`
  - `history tail --n 20`

### Long term

#### 7) Stable public API boundary

As the project grows, it may need a clear public API boundary:

- document supported imports
- avoid breaking changes without deprecation periods
- add a compatibility test suite for the public surface

#### 8) Versioning and release process

The repo contains a release workflow for tagged builds. As releases mature:

- adopt semantic versioning
- document release steps
- ensure CI artifacts are reproducible

### Non-goals

This project intentionally does not aim to:

- replace a full workflow orchestrator
- provide distributed execution
- provide a full policy engine
- support arbitrary scripting in configs

The goal is to provide a small, deterministic toolkit that you can embed into larger systems.

