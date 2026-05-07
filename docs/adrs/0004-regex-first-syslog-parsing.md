## ADR 0004: Regex-first syslog parsing

### Status

Accepted

### Context

Syslog formats vary; fully generic syslog parsing is complex and often requires heavy dependencies.

### Decision

Use a conservative, regex-first parser for RFC3164-like lines covering common Linux auth logs.
Reject unknown formats explicitly.

### Consequences

- Predictable behavior and fewer false parses
- Requires operational process to add fixtures for new variants

