## ADR 0002: Deterministic JSON output

### Status

Accepted

### Context

Pipelines are used in incident response and regression testing. Non-deterministic output ordering makes diffs noisy and brittle.

### Decision

All JSON serialization paths default to stable ordering (sorted keys) and stable separators where appropriate.

### Consequences

- Golden fixtures remain stable across runs
- Debugging and audits become easier
- Minor CPU overhead for key sorting is acceptable for correctness-focused workflows

