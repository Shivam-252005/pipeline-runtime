## ADR 0008: Treat null vs missing explicitly

### Status

Accepted

### Context

Downstream schemas and SIEMs often treat explicit `null` differently than an absent field (mapping conflicts, query semantics).

### Decision

Provide explicit transforms for null-handling (e.g., dropping nulls at selected paths) rather than implicit behavior.

### Consequences

- Operators can align output to downstream expectations
- Avoids silently mutating payload semantics

