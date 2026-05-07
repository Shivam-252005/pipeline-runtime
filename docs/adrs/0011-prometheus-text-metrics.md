## ADR 0011: Prometheus text format metrics

### Status

Accepted

### Context

Operators want lightweight metrics without coupling the runtime to a specific monitoring stack.

### Decision

Expose counters in Prometheus text format over HTTP (`/metrics`) and keep the metrics surface intentionally small.

### Consequences

- Works with common scrape-based tooling
- Avoids heavy dependencies and client libraries

