## ADR 0009: Layered configuration with includes

### Status

Accepted

### Context

Operators need environment-specific config while keeping shared pipeline logic in one place.

### Decision

Support config includes and layered overrides (file + env + CLI).

### Consequences

- Enables DRY configuration across environments
- Requires cycle detection and clear precedence rules

