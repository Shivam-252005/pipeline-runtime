## ADR 0019: DAG execution for multi-stage workflows

### Status

Accepted

### Context

Some pipelines require branching and explicit dependencies that are awkward in a simple linear list.

### Decision

Provide a DAG spec and runner for dependency-aware execution, while keeping the linear pipeline runner as the default.

### Consequences

- Supports more complex workflows without external orchestrators
- Adds validation complexity (cycles, missing nodes)

