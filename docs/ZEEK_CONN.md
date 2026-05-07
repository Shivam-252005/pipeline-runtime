## Zeek conn.log integration

This runtime can ingest a **Zeek `conn.log`** file (TSV) and map rows into a stable OCSF-like network event shape.

### Input format

Zeek logs typically include header lines like `#fields` and `#separator`. The parser:

- reads `#fields` to determine column order
- ignores other `#...` lines
- expects tab-separated data rows

See `tests/fixtures/security/zeek_conn.log` for a representative sample.

### Usage (library)

```python
from pipeline_runtime.integrations.security_logs.zeek_tsv import iter_zeek_conn_events, conn_to_ocsf_like

events = list(iter_zeek_conn_events(open("conn.log", "r", encoding="utf-8")))
normalized = [conn_to_ocsf_like(e) for e in events]
```

