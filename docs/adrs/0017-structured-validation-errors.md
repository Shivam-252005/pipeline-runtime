## ADR 0017: Structured validation errors

### Status

Accepted

### Context

Operators need actionable errors for broken configs/payloads without parsing unstructured strings.

### Decision

Validation failures use `ValidationError` with structured issues (path, message, code).

### Consequences

- Improves CLI and API error reporting
- Makes it easier to build higher-level tooling around this runtime

