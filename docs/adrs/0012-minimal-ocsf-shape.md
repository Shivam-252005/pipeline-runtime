## ADR 0012: Minimal OCSF-like normalized shape

### Status

Accepted

### Context

Full OCSF coverage is large and evolving. Most security log pipelines need a stable subset to route and enrich events.

### Decision

Normalize into a small, stable OCSF-inspired event shape with explicit classification fields.

### Consequences

- Enables routing and enrichment with predictable fields
- Keeps implementation approachable and dependency-free

