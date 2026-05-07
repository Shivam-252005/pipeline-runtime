## Windows Security Event JSON integration

This runtime supports offline ingestion of **Windows Security Event** JSON records and maps common logon events into the
project’s stable OCSF-like event shape.

### Supported events (initial)

- **4624**: Successful logon → `windows_logon_succeeded`
- **4625**: Failed logon → `windows_logon_failed`

### Input format

The parser expects one JSON object per line (JSONL). It supports common collector shapes:

- `{"EventID": 4624, "TimeCreated": "..." , "EventData": {...}}`
- `{"EventID": 4625, "TimeCreated": {"SystemTime": "..."} , "EventData": {...}}`

See `tests/fixtures/security/windows_security_events.jsonl` for a representative sample.

### Usage (library)

```python
from pipeline_runtime.integrations.security_logs.windows_security import (
    parse_windows_security_event_json,
    windows_to_ocsf_like,
)

ev = parse_windows_security_event_json('{"EventID":4624,"TimeCreated":"...","EventData":{...}}')
normalized = windows_to_ocsf_like(ev)
```

