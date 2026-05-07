## Runbook: SIEM forwarder handoff (JSONL)

This runtime writes “ready to ship” JSONL files. A separate forwarder (Fluent Bit, Vector, custom agent)
is responsible for network delivery and retries.

### Checklist

- Confirm the forwarder can read JSONL reliably (one JSON object per line).
- Confirm file rotation policy for `/tmp/*.jsonl` (or your configured output directory).
- Confirm forwarder redaction rules do not re-introduce sensitive fields via log enrichment.

### Splunk HEC JSONL

Generate HEC envelopes:

```bash
pipeline-runtime security normalize-syslog-file \
  --input /var/log/auth.log \
  --output /var/spool/pipeline/splunk.hec.jsonl \
  --format splunk-hec \
  --hec-host $(hostname) \
  --hec-index security
```

### Elastic ECS JSONL

Generate minimal ECS docs:

```bash
pipeline-runtime security normalize-syslog-file \
  --input /var/log/auth.log \
  --output /var/spool/pipeline/elastic.ecs.jsonl \
  --format ecs
```

### Validation

- Sample 5–10 lines and ensure fields exist (`time`, `class_name`, `activity`, `src_endpoint.ip` when present).
- Ensure `_warnings` are absent in strict mode (or explicitly routed).

