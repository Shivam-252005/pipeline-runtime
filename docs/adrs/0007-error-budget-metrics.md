## ADR 0007: Error budget as first-class operational artifact

### Status

Accepted

### Context

Security pipelines are high-signal; operators need measurable targets for parse success and redaction correctness.

### Decision

Maintain an explicit error budget document and wire CLI/metrics output to support measuring it.

### Consequences

- Encourages operational ownership
- Makes “quality bar” measurable for pipeline changes

