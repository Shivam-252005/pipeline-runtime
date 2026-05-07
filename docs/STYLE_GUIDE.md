## Style guide

This style guide captures the conventions used in this repository.

### Python

- Target Python: 3.11+
- Keep modules small and focused.
- Prefer pure functions and deterministic behavior.
- Avoid implicit mutation of input objects (copy-on-write where reasonable).

### Errors

- Use `ValidationError` + `Issue` for user-facing validation failures.
- Prefer stable `kind` identifiers so tests and consumers can distinguish failure classes.

### Determinism

- Sort keys in JSON output where it matters.
- Sort plugin names and registry items by stable keys.
- Avoid relying on hash iteration order or filesystem order.

### CLI

- Keep output stable (sorted keys, consistent formatting).
- Print fatal errors with `error:` prefix.
- Use exit code `2` for user/config/spec errors.

### Documentation

- Prefer runnable examples.
- Keep docs in `docs/` and link from `README.md`.
- When adding a feature, update at least one doc page and add tests.

### Git history hygiene

This repository should not contain:

`Co-authored-by: Cursor <cursoragent@cursor.com>`

If a tool automatically appends that trailer, remove it before pushing.

