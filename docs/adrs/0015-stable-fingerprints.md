## ADR 0015: Stable fingerprints for routing and dedupe

### Status

Accepted

### Context

Security events often need deduplication and stable correlation identifiers across systems.

### Decision

Encourage computing stable fingerprints from a selected set of normalized fields and storing them in metadata.

### Consequences

- Improves correlation across exports
- Requires careful field selection to avoid sensitive data leakage

