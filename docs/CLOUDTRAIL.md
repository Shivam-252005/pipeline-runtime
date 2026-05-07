## AWS CloudTrail integration

This runtime supports offline ingestion of **AWS CloudTrail** JSON records (JSONL) and maps common identity/security events
into the project’s OCSF-like normalized shape.

### Supported events (initial)

- `ConsoleLogin` → `aws_console_login`
- `AssumeRole` → `aws_assume_role`

### Input format

CloudTrail is JSON. Many collectors store it as JSONL (one record per line).
See `tests/fixtures/security/cloudtrail_auth.jsonl` for representative samples.

### Usage (library)

```python
from pipeline_runtime.integrations.security_logs.cloudtrail import parse_cloudtrail_json, cloudtrail_to_ocsf_like

ev = parse_cloudtrail_json('{"eventSource":"signin.amazonaws.com","eventName":"ConsoleLogin", ...}')
normalized = cloudtrail_to_ocsf_like(ev)
```

