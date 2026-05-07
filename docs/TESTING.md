## Testing

This repository prefers deterministic, fast tests that run locally and in CI.

### Running tests

From the repository root:

```bash
python -m pytest -q
```

If `pytest` is not on your PATH, always use `python -m pytest`.

### Test structure

- `tests/test_*.py` contains unit tests and small integration tests.
- Tests avoid network access.
- Tests avoid slow timing assumptions where possible.

### What we test (examples)

#### Config parsing

Config parsing tests cover:

- default values
- type validation
- negative TTL validation
- environment override parsing
- layered config sources (deep merge)
- include expansion and cycle detection
- CLI overrides parsing (`key=value`)

#### Processor behavior

Processor tests cover:

- strict vs non-strict behavior where applicable
- path parsing and functional updates (non-mutating behavior)
- casting behavior and error surfaces
- redaction semantics
- expression enrichment behavior

#### JSONL I/O

JSONL tests cover:

- writer append behavior
- reader iteration
- missing-file behavior
- run log append + tail behavior

#### CLI commands

CLI tests are intentionally small but ensure:

- commands execute successfully
- JSON output is parseable where relevant
- schema and config dump commands work

### CI

GitHub Actions runs:

- unit tests across multiple Python versions
- linting (ruff)
- type checking (mypy)
- security audit (pip-audit)

### Writing new tests

Guidelines:

- Prefer pure functions and deterministic fixtures.
- Avoid sleeping in tests. If you must deal with time:
  - inject timestamps (e.g. `created_ms=...`) rather than relying on wall-clock time
  - use short timeouts and retry loops for networking tests
- Keep tests readable: arrange → act → assert.

### Flaky test avoidance

Common sources of flakes and the project stance:

- **ports**: when binding a local server, bind the socket in the foreground before starting background threads
- **timing**: avoid hard-coded sleeps; prefer polling with a deadline
- **ordering**: use stable ordering rules and test them explicitly

