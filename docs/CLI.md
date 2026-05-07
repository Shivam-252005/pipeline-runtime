## CLI

The CLI entrypoint is the console script:

- `pipeline-runtime`

It is intentionally small and predictable. Commands are grouped by purpose:

- pipeline commands (`run`, `run-batch`, `bench`)
- configuration commands (`validate`, `dump-config`, `schema`)
- DAG commands (`dag ...`)
- plugin introspection (`plugins`)
- local observability (`serve-metrics`)

### Conventions

- JSON output uses stable key sorting.
- Errors are printed to stderr with a short `error:` prefix.
- Exit codes:
  - `0`: success
  - `2`: user/config/spec error

### `run`

Run a pipeline once.

```bash
pipeline-runtime run --config ./examples/config/basic.yml --payload '{"x": 1}'
```

#### Formatting output

```bash
pipeline-runtime run --config ./examples/config/basic.yml --payload '{"x": 1}' --pretty
```

#### Printing a report

```bash
pipeline-runtime run --config ./examples/config/basic.yml --payload '{"x": 1}' --report
```

#### Overriding config values

Use `--set` with dotted keys:

```bash
pipeline-runtime run \
  --config ./examples/config/basic.yml \
  --set cache.ttl_sec=0 \
  --payload '{"x": 1}'
```

#### Using built-in processors via flags

The CLI exposes a small number of built-in processors as composable flags.

Require keys:

```bash
pipeline-runtime run --config c.yml --payload '{"x": 1}' --require-key x
```

Drop paths:

```bash
pipeline-runtime run --config c.yml --payload '{"user": {"id": "u1"}}' --drop-path user.id
```

Rename paths:

```bash
pipeline-runtime run --config c.yml --payload '{"user": {"email": "a@b"}}' --rename-path user.email=user.contact.email
```

Redact:

```bash
pipeline-runtime run --config c.yml --payload '{"token": "t"}' --redact-path token
```

Cast:

```bash
pipeline-runtime run --config c.yml --payload '{"x": "2"}' --cast x=int
```

Enrich:

```bash
pipeline-runtime run --config c.yml --payload '{"x": 1, "y": 2}' --enrich sum="x + y"
```

### `run-batch`

Run a pipeline over a JSONL file.

Input JSONL:

```jsonl
{"x": 1}
{"x": 2}
```

Run:

```bash
pipeline-runtime run-batch --config c.yml --input in.jsonl --output out.jsonl --report
```

Notes:

- input rows must be JSON objects
- output rows are written as JSON objects
- the tool writes in chunks to avoid holding the entire batch in memory

### `bench`

Micro-benchmark a pipeline run:

```bash
pipeline-runtime bench --config c.yml --payload '{"x": 1}' --iters 10000
```

The output is JSON:

```json
{"iters":10000,"seconds_per_iter":0.00001,"seconds_total":0.1}
```

### `validate`

Validate a config:

```bash
pipeline-runtime validate --config c.yml
```

### `dump-config`

Print the merged config:

```bash
pipeline-runtime dump-config --config c.yml
pipeline-runtime dump-config --config c.yml --format json --pretty
```

### `schema`

Print the JSON schema for `AppConfig`:

```bash
pipeline-runtime schema --pretty
```

### `plugins`

List processor plugin names discovered from entry points:

```bash
pipeline-runtime plugins
```

### `serve-metrics`

Start a tiny server that exposes `/healthz` and `/metrics`:

```bash
pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000
```

### `dag ...`

See `docs/DAG.md` for the DAG CLI and spec format.

