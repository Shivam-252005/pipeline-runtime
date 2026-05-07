## ADR 0001: Offline SIEM export (JSONL)

### Status

Accepted

### Context

Security log pipelines often run without outbound network access. Operators still need a way to deliver events to SIEM systems.

### Decision

The runtime writes **JSONL** output files in normalized form and in SIEM-friendly envelopes (e.g., Splunk HEC), leaving
network delivery and retries to a dedicated forwarder.

### Consequences

- Simpler runtime and fewer failure modes in the critical path
- Forwarder configuration becomes the integration boundary
- Requires clear operational runbooks for rotation and delivery guarantees

