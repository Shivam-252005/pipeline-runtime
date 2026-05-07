## ADR 0013: Minimal ECS mapping

### Status

Accepted

### Context

Elastic Common Schema is broad; mapping every field is out of scope for a lightweight runtime.

### Decision

Provide a minimal ECS mapping focused on authentication/authorization search and aggregation.

### Consequences

- Useful “out of the box” for common dashboards
- Leaves advanced mappings to downstream processors/plugins

