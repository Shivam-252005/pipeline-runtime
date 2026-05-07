# Runbook: incident response for auth anomalies

This runbook describes a realistic workflow for responding to “auth anomaly” alerts
in a security log pipeline (SSH brute-force / suspicious sudo).

## Inputs

- `security.normalized.jsonl` output produced by normalization + processor chain
- Optional: `splunk.hec.jsonl` output produced for SIEM forwarding
- Local run history (`RunHistory` SQLite and/or JSONL run log) if enabled

## Triage checklist

1) **Confirm data freshness**

- Check ingestion time window (last N minutes)
- Ensure the shipper is still forwarding logs

2) **Scope blast radius**

- Count unique source IPs targeting the host
- Identify affected hostnames / services
- Identify whether attempts are distributed (botnet-like) or single source

3) **Confirm signal quality**

- Validate parsing success rate (high parse failure suggests format drift)
- Spot-check a few raw syslog lines vs normalized output

## Suggested queries (JSONL tooling)

Because JSONL is append-only, you can do quick local triage without SIEM access:

- Tail latest normalized events (from file):
  - Use your org tooling (or `tail -n 200`) to inspect recent events.
- Filter events by activity:
  - `ssh_login_failed`
  - `sudo_command`

## Escalation policy

- **P1**: active brute-force targeting production jump hosts or privileged accounts
- **P2**: elevated background noise but sustained failures from limited sources
- **P3**: false positive / parsing drift / benign automation

## Containment steps

- Block source IPs at the edge / host firewall (if appropriate)
- Rotate credentials if there is evidence of compromise
- Confirm MFA / key-based auth enforcement on affected services

## Post-incident actions

- Add/adjust redaction paths if sensitive fields leaked into outputs
- Add regression fixtures for new syslog patterns
- Update parsers/classifiers if formats changed

