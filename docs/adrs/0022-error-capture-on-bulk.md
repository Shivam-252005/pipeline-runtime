## ADR 0022: Error capture for bulk normalization

### Status

Accepted

### Context

Bulk file processing needs observability: operators want to know which lines failed and why.

### Decision

Expose strict mode, error counts, and optional bad-line capture for bulk normalization commands.

### Consequences

- Easier debugging and incident response
- Makes failure handling an explicit operational choice

