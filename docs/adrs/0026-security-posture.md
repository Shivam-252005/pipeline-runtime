## ADR 0026: Security posture and defaults

### Status

Accepted

### Context

This runtime is used in security-sensitive contexts; defaults should minimize risk.

### Decision

- Prefer explicit configuration over implicit behavior
- Keep network egress out of the core runtime
- Treat redaction rules and fixtures as security-sensitive artifacts

### Consequences

- Safer defaults for operators
- More documentation and runbook requirements

