## Suricata EVE integration

This runtime supports offline ingestion of **Suricata EVE JSON** by parsing EVE JSON lines and mapping them into the
project's stable OCSF-like shape.

### Input format

EVE is JSON-per-line. A minimal fixture lives at `tests/fixtures/security/suricata_eve.jsonl`.

### Usage (library)

```python
from pipeline_runtime.integrations.security_logs.suricata_eve import parse_eve_json, eve_to_ocsf_like

ev = parse_eve_json('{"event_type":"alert","timestamp":"..."}')
normalized = eve_to_ocsf_like(ev)
```

### Notes

- Mapping is intentionally minimal; treat additional fields as `metadata`.
- Prefer adding new fixture samples when you encounter a new Suricata event variant.

