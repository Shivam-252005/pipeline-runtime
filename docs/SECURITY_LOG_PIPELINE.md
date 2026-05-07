# Security log pipeline (production workflow)

This document describes a realistic “security log pipeline” workflow using `pipeline-runtime`.

## Goals

- Normalize heterogeneous security events to a stable schema
- Redact secrets and high-risk fields
- Enrich events with derived fields (classifications, stable keys)
- Produce outputs that can be shipped to a SIEM (Splunk/Elastic/Sentinel) by a separate forwarder
- Keep local run history for incident response and regression analysis

## Inputs (typical)

- Linux auth logs (RFC3164-like syslog)
- Sudo events
- SSH daemon events (success/failure)
- Application audit logs (JSON)

## Normalization stage (syslog → OCSF-like)

Use the built-in syslog integration:

```bash
pipeline-runtime security normalize-syslog --line \
  "May  7 01:23:45 host1 sshd[1234]: Failed password for invalid user admin from 1.2.3.4 port 2222 ssh2" --pretty
```

For files:

```bash
pipeline-runtime security normalize-syslog-file --input /var/log/auth.log --output /tmp/security.normalized.jsonl
```

## Pipeline stage (processors)

Typical processor chain for security events:

- require critical keys
- redact secrets (`auth.token`, `headers.authorization`, cookies, passwords)
- compute stable fingerprints (hash of selected fields)
- enrich with “risk” and “routing” signals

Use a pipeline spec config:

```yaml
env: {service: "auth-ingest", region: "us-east-1"}
strict: true

processors:
  - op: redact_paths
    priority: 10
    params:
      paths: [headers.authorization, credentials.password, auth.token]
      replacement: "***"

  - op: stable_hash_fields
    priority: 20
    params:
      paths: [class_name, activity, device.hostname, src_endpoint.ip]
      out: meta.fingerprint

  - op: enrich_expressions
    priority: 30
    params:
      mapping:
        derived.pipeline: "'security-log-normalization'"
        derived.is_auth: "class_name == 'authentication'"
```

## SIEM export (offline HEC JSONL)

Many production environments avoid giving the pipeline process direct network egress.
Instead, the runtime writes “ready-to-forward” payloads.

To produce Splunk HEC JSONL envelopes:

```bash
pipeline-runtime security normalize-syslog-file \\
  --input /var/log/auth.log \\
  --output /tmp/splunk.hec.jsonl \\
  --format splunk-hec \\
  --hec-host myhost01 \\
  --hec-index security
```

Then forward `/tmp/splunk.hec.jsonl` using your organization’s shipper of choice.

## Used in

This setup is commonly used in:

- “host-based intrusion detection” pipelines (SSH brute-force detection)
- access-control audits (sudo command tracking)
- compliance monitoring (privileged access review)
- incident response workflows (local run history + reproducible config)

