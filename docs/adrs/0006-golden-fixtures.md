## ADR 0006: Golden fixtures for security events

### Status

Accepted

### Context

Small parsing changes can silently alter normalized output. Security pipelines need stable regressions tests tied to real data.

### Decision

Maintain golden fixture files under `tests/fixtures/security/` and assert invariants on normalization output.

### Consequences

- Detects accidental schema drift
- Encourages collecting representative samples during incidents

