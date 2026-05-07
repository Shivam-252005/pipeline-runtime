## Known limitations

This project intentionally favors **deterministic, dependency-light** building blocks. That comes with trade-offs.

### Syslog parser coverage

- The RFC3164 parser supports a conservative subset common to Linux auth logs.
- Formats that differ (custom tags, nonstandard timestamps, missing host/app) may be rejected.
- Keep adding real samples to `tests/fixtures/security/` as you encounter new variants.

### Timestamp fidelity

- RFC3164 timestamps do not include a year.
- The parser infers a year based on a reference time (helps around Dec/Jan rollover, but cannot be perfect without an upstream year signal).

### Offline SIEM export

- HEC and ECS outputs are written as JSONL for a separate forwarder/shipper.
- This runtime does not handle network retries, batching to remote SIEM endpoints, or credential management.

### Schema scope

- OCSF-like normalization is intentionally minimal and not a full OCSF implementation.
- ECS mapping is also minimal and designed for “good enough” search/aggregation rather than full fidelity.

