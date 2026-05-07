## ADR 0024: Export config schema

### Status

Accepted

### Context

Teams want to validate configuration in CI and generate documentation from a machine-readable schema.

### Decision

Support exporting a JSON schema for the application config shape.

### Consequences

- Enables automated validation and tooling
- Requires schema evolution discipline as versions change

