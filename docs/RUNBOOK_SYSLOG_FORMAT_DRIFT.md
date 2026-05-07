## Runbook: Syslog format drift

### Symptoms

- `security normalize-syslog-file` reports non-zero `rows_error`
- New daemon versions produce auth lines that no longer match the parser
- Golden fixture tests fail after adding new samples

### Immediate actions

1. Capture a representative sample of failing lines (10–50 lines).
2. Run with bad line capture enabled:

```bash
pipeline-runtime security normalize-syslog-file \
  --input /var/log/auth.log \
  --output /tmp/out.jsonl \
  --error-output /tmp/bad-lines.log
```

3. Add the failing samples to `tests/fixtures/security/syslog_mixed.log` (or a new fixture file).

### Fix

- Update `src/pipeline_runtime/integrations/security_logs/syslog.py` regex conservatively.
- Add a unit test for the new pattern.
- Prefer “reject unknown” over “best effort parse” for security signals.

### Post-incident

- Record the new format and the fix in `docs/DEVLOG.md`.
- Ensure the error budget for parse success rate is still met.

