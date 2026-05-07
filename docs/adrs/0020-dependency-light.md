## ADR 0020: Dependency-light core

### Status

Accepted

### Context

Security agents often run on restricted hosts where adding heavy dependencies increases risk and operational burden.

### Decision

Keep the core runtime dependency-light and prefer standard library implementations for critical functionality.

### Consequences

- Easier auditing and deployment
- Some advanced features remain out of scope or are delegated to plugins

