## 12-week roadmap (2 commits / week)

This roadmap is designed for a steady cadence of **2 commits/week**:

- **Commit A (maintenance)**: tests/fixtures, doc updates, small bugfix/refactor
- **Commit B (feature)**: one focused feature/integration/rule/sink improvement

### Week 1

- **A**: Add golden fixtures for Windows Security events (more variants, edge cases)
- **B**: Add Windows Security subcommand to CLI (`security normalize-windows-json`)

### Week 2

- **A**: Add CloudTrail fixture variants (failed ConsoleLogin, errorCode paths)
- **B**: Add CloudTrail normalization for MFA-related signals (best-effort from `additionalEventData`)

### Week 3

- **A**: Add Zeek conn.log fixture variants (missing fields, unset fields)
- **B**: Add Zeek DNS log parser (`dns.log`) with OCSF-like mapping

### Week 4

- **A**: Add Suricata EVE fixtures for HTTP/TLS events
- **B**: Add Suricata EVE mapping for TLS SNI / JA3 metadata (best-effort)

### Week 5

- **A**: Add a performance regression benchmark for normalization throughput (syslog + cloudtrail)
- **B**: Add a spool-directory sink with simple rotation metadata (offline forwarder handoff)

### Week 6

- **A**: Improve error reporting for bulk normalization (error summaries + sample error lines)
- **B**: Add brute-force detector rule (SSH + Windows logon failures) producing derived risk fields

### Week 7

- **A**: Add redaction fixture tests for high-risk fields (tokens, auth headers) across integrations
- **B**: Add Sentinel JSONL sink format (offline export)

### Week 8

- **A**: Add schema validation reports for normalized events (OCSF-like invariants)
- **B**: Add ECS mapping improvements for Windows/CloudTrail fields (minimal, safe defaults)

### Week 9

- **A**: Add runbook updates for log format drift (Windows collectors, CloudTrail record shapes)
- **B**: Add auditd (Linux) parser for common auth/sudo events (best-effort mapping)

### Week 10

- **A**: Add more property-like tests for parsers (deterministic rejection/acceptance)
- **B**: Add nginx access log parser for security-relevant signals (auth failures, unusual user agents)

### Week 11

- **A**: Add doc improvements: integration matrix + “known limitations” updates
- **B**: Add a small “rules catalog” CLI command to list available detection rules and params

### Week 12

- **A**: Stabilize and prune: refactor hot paths, improve docs, tighten tests
- **B**: Cut a tagged release and update `docs/CHANGELOG.md`

