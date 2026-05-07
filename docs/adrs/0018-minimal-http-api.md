## ADR 0018: Minimal local HTTP API

### Status

Accepted

### Context

Some deployments prefer calling the runtime via HTTP from a supervisor or local agent.

### Decision

Ship a minimal HTTP API for validation and execution, intended for localhost use.

### Consequences

- Enables integration without embedding Python
- Keeps the server surface area small and auditable

