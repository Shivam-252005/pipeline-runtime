## Storage

The toolkit provides small, local-first storage helpers for:

- run history (SQLite)
- append-only run logs (JSONL)
- JSONL utilities (read/write)

These are intended for debugging, local iteration, and deterministic tests.

### JSONL utilities

JSONL is a file format where each line is a JSON value (in this project: typically a JSON object).

#### Writer

```python
from pathlib import Path
from pipeline_runtime.storage.jsonl import JsonlWriter

JsonlWriter(Path("rows.jsonl")).append([{"a": 1}, {"b": 2}])
```

Properties:

- creates parent directories
- validates each row is a dict
- writes compact JSON with stable key sorting

#### Reader

```python
from pathlib import Path
from pipeline_runtime.storage.jsonl import JsonlReader

for row in JsonlReader(Path("rows.jsonl")).iter_rows():
    print(row)
```

Properties:

- yields dict rows
- skips blank lines
- raises if a row is not an object
- if file is missing, yields nothing

### JSONL run logs

`JsonlRunHistory` is an append-only run log, which stores the same information as the SQLite run history
but in a streaming-friendly format.

```python
from pathlib import Path
from pipeline_runtime.storage.runlog import JsonlRunHistory

h = JsonlRunHistory(Path("runs.jsonl"))
h.add(payload_in={"x": 1}, payload_out={"x": 2}, meta={"env": "dev"})
```

Read records:

```python
for r in h.iter():
    print(r.run_id, r.created_ms)
```

Tail:

```python
latest = h.tail(10)
```

Use JSONL run logs when:

- you want a file you can inspect with `tail -n`
- you want to stream run events to another system
- you want to avoid a database dependency

### SQLite run history

`RunHistory` stores runs in a SQLite database.

```python
from pathlib import Path
from pipeline_runtime.storage.history import RunHistory, RunRecord

h = RunHistory(Path("runs.sqlite"))
h.add(RunRecord(run_id="r1", created_ms=123, payload_in={"x": 1}, payload_out={"x": 2}, meta={"env": "dev"}))
print(h.count())
```

Use SQLite run history when:

- you want durable local storage with query-like access
- you want to de-duplicate runs by `run_id`
- you expect many runs and want WAL mode for reliability

### Choosing a format

Rules of thumb:

- Choose **JSONL** for streaming and human inspection.
- Choose **SQLite** for durability and efficient lookups.

The two are intentionally compatible at the schema level (they both store `RunRecord` fields).

