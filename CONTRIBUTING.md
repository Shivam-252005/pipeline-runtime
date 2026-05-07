## Contributing

Thanks for contributing to **pipeline-runtime**.

### Development setup

- Install editable dependencies and run tests from this directory:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

### Linting and type checking

This project uses **ruff** and **mypy** (kept intentionally lightweight):

```bash
ruff check .
mypy --show-error-codes src/pipeline_runtime
```

### Guidelines

- Keep changes small and focused.
- Add or update tests when behavior changes.
- Prefer deterministic behavior (stable ordering and stable serialization).
- Avoid adding heavyweight dependencies unless there’s a clear user-facing benefit.

### Commit hygiene

- Keep commit messages descriptive.
- Avoid automated commit trailers not desired in this repository.

