## ADR 0021: CLI compatibility mode for `run`

### Status

Accepted

### Context

Operators often paste `pipeline-runtime --config ... --payload ...` out of habit.

### Decision

If the first CLI argument starts with `--`, interpret it as `run` for backward-compatible ergonomics.

### Consequences

- Fewer operator errors
- Small amount of CLI parsing complexity

