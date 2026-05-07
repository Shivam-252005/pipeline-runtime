## Operations

This page collects operational notes for running the toolkit in different environments.

### Installation

Install editable for development:

```bash
python -m pip install -e ".[dev]"
```

Install as a regular package:

```bash
python -m pip install .
```

### Python version

The package targets Python 3.11+.

### Running the CLI

After installation, run:

```bash
pipeline-runtime --help
```

### Environment variables

The configuration loader supports environment variables prefixed by `SCC_`.

Example:

```bash
export SCC_ENV=prod
export SCC_STRICT=false
export SCC_CACHE__TTL_SEC=0
```

### Config layering

When multiple sources apply:

1) included files (`include:`)
2) the including file
3) CLI overrides (`--set`)
4) environment overrides (`SCC_...`) inside `load_config`

This ordering is designed so “closest” config (CLI/env) wins.

### Running in CI

The repository includes GitHub Actions workflows for:

- tests (multiple Python versions)
- linting (ruff)
- type checking (mypy)
- dependency auditing (pip-audit)
- CodeQL analysis

### Producing artifacts

The release workflow builds:

- sdist
- wheel

It can publish to PyPI when a tag `v*` is pushed and a `PYPI_API_TOKEN` secret is present.

### Local metrics endpoint

For local debugging you can run:

```bash
pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000
```

This server is intentionally minimal:

- no auth
- no TLS
- no request logging

Use it behind a proxy if you expose it beyond localhost.

### Batch processing notes

`run-batch` reads JSONL and writes JSONL.

Recommended practice:

- keep input records as JSON objects
- keep output deterministic (sorted keys)
- avoid very large single-line JSON objects if you want human inspection

### SQLite run history

SQLite history uses WAL mode by default.

Operational notes:

- keep the database on local disk for best performance
- if the file is on a network filesystem, WAL behavior may differ

### JSONL run logs

JSONL run logs are append-only.

Operational notes:

- rotate the file if it grows large
- compress for archival (e.g. gzip)

### Debugging failures

When diagnosing failures:

- validate the config first (`validate`)
- dump merged config (`dump-config`)
- run with `--report` to capture run stats

