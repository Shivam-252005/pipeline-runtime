## ADR 0003: Strict vs non-strict processing

### Status

Accepted

### Context

Production pipelines need a clear policy for validation failures: either fail fast or continue with warnings.

### Decision

Processors support a `strict` mode via `ProcessorContext`. In strict mode, processors raise structured `ValidationError`.
In non-strict mode, processors avoid dropping data silently and may annotate warnings.

### Consequences

- Allows “best effort” ingestion while still surfacing issues
- Enables hard-fail configurations for compliance/IR pipelines

