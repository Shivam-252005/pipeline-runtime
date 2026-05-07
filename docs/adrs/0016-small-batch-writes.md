## ADR 0016: Write outputs in bounded batches

### Status

Accepted

### Context

Bulk processing can exhaust memory if outputs are buffered indefinitely.

### Decision

Prefer bounded batch writes (e.g., 1000 rows) for JSONL export paths.

### Consequences

- Predictable memory usage
- Slightly more I/O operations, acceptable for offline workflows

