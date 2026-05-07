## ADR 0010: SQLite-backed run history

### Status

Accepted

### Context

Incident response requires querying past runs by time, metadata, and run id.

### Decision

Provide a local SQLite history implementation for structured querying, with JSONL as a simpler alternative.

### Consequences

- Enables efficient querying without external services
- Keeps artifacts local to the operator’s environment

