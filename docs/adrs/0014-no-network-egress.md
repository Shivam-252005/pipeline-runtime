## ADR 0014: Runtime does not require network egress

### Status

Accepted

### Context

Security workloads frequently run on constrained hosts or in restricted segments.

### Decision

Keep runtime operation fully offline by default; export artifacts for external systems rather than requiring network calls.

### Consequences

- Fewer secrets and credentials in the runtime
- Easier to deploy in hardened environments

