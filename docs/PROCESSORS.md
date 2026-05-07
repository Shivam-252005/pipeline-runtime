## Built-in processors

This document describes the built-in processors shipped in `pipeline_runtime.processors.builtins`.

### Processor model recap

A **processor** is a callable that transforms a JSON-object payload.

Supported call signatures:

- **v2**: `(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]`
- **legacy**: `(payload: dict[str, Any]) -> dict[str, Any]`

The registry supports both and the pipeline always passes context.

### Path syntax

Several processors operate on **paths**.

Supported path formats:

- `a.b.c` (dotted)
- `$.a.b.c` (JSONPath-ish; only the `$` prefix is supported)

The syntax is intentionally small (no wildcards, no array indexing) to keep the toolkit dependency-free.

### Common strictness behavior

Many processors use `ctx.strict`:

- **strict**: missing/invalid input raises `ValidationError`
- **non-strict**: processor attempts best-effort behavior and returns a payload (sometimes with warnings)

Some processors also accept `strict=` to override `ctx.strict` for that processor instance.

---

## `require_keys(keys)`

Ensures required top-level keys exist.

```python
from pipeline_runtime.processors.builtins import require_keys
from pipeline_runtime.processors.base import ProcessorContext

proc = require_keys(["x", "y"])
out = proc({"x": 1, "y": 2}, ProcessorContext(env="dev", strict=True))
```

If strict and missing keys, raises `ValidationError` with one `Issue` per key.

---

## `add_field(name, value)`

Adds (or overwrites) a top-level field.

```python
from pipeline_runtime.processors.builtins import add_field

proc = add_field("env", "dev")
```

---

## `drop_field(name)`

Drops a top-level field if present.

---

## `rename_field(old, new)`

Renames a top-level field if present.

---

## `schema_validate(schema, allow_extra=None)`

Validates a payload against an `ObjectSchema`.

```python
from pipeline_runtime.core.schema import ObjectSchema, int_field
from pipeline_runtime.processors.builtins import schema_validate
from pipeline_runtime.processors.base import ProcessorContext

schema = ObjectSchema(fields=(int_field("x", required=True),), allow_extra=True)
proc = schema_validate(schema)
out = proc({"x": 1, "extra": "ok"}, ProcessorContext(env="dev", strict=True))
```

Notes:

- This is a payload-level validation step, not a config validation step.
- `allow_extra=` can override `schema.allow_extra` without rebuilding the schema.

---

## `drop_paths(paths)`

Drops nested paths.

Example:

```python
from pipeline_runtime.processors.builtins import drop_paths
from pipeline_runtime.processors.base import ProcessorContext

proc = drop_paths(["user.password", "token"])
out = proc({"user": {"password": "secret"}, "token": "t"}, ProcessorContext(env="dev", strict=True))
```

---

## `rename_paths(mapping)`

Renames nested paths.

```python
from pipeline_runtime.processors.builtins import rename_paths

proc = rename_paths({"user.email": "user.contact.email"})
```

The implementation:

- reads `src`
- deletes `src`
- sets `dst` (creating intermediate dicts)

Overlapping paths are rejected (e.g. `a` and `a.b`) to avoid ambiguous behavior.

---

## `select_paths(paths, strict=None)`

Projects the payload to a subset of paths.

The output keys are the **path strings themselves**, making the projection explicit and stable.

Example:

```python
from pipeline_runtime.processors.builtins import select_paths

proc = select_paths(["user.id", "$.user.email"])
out = proc({"user": {"id": "u1", "email": "a@b"}}, ProcessorContext(env="dev", strict=True))
assert out == {"user.id": "u1", "$.user.email": "a@b"}
```

---

## `normalize_payload_keys(lower=True, strip=True)`

Normalizes top-level keys:

- `strip=True`: strip surrounding whitespace
- `lower=True`: lowercase keys

Example:

```python
from pipeline_runtime.processors.builtins import normalize_payload_keys

proc = normalize_payload_keys()
out = proc({" X ": 1, "Y": 2}, ProcessorContext(env="dev", strict=True))
assert out == {"x": 1, "y": 2}
```

---

## `cast_fields(mapping, strict=None)`

Casts values at paths.

Supported target types:

- `int`
- `float`
- `str`
- `bool` (accepts common strings like `true/false/on/off/1/0`)

Example:

```python
from pipeline_runtime.processors.builtins import cast_fields

proc = cast_fields({"x": "int", "flag": "bool", "pi": "float"})
out = proc({"x": "2", "flag": "true", "pi": "3.5"}, ProcessorContext(env="dev", strict=True))
```

Strictness behavior:

- missing path: error in strict mode, skipped in non-strict mode
- failed cast: error in strict mode, skipped in non-strict mode

---

## `redact_paths(paths, replacement="***")`

Replaces values at paths with `replacement`.

Example:

```python
from pipeline_runtime.processors.builtins import redact_paths

proc = redact_paths(["token", "user.password"])
out = proc({"token": "t", "user": {"password": "p"}}, ProcessorContext(env="dev", strict=True))
```

---

## `enrich_expressions(mapping, strict=None)`

Computes values using the expression language and stores them at output paths.

Example:

```python
from pipeline_runtime.processors.builtins import enrich_expressions

proc = enrich_expressions({"sum": "x + y", "user.id_copy": "user_id"})
out = proc({"x": 1, "y": 2, "user_id": "u1"}, ProcessorContext(env="dev", strict=True))
assert out["sum"] == 3
assert out["user"]["id_copy"] == "u1"
```

Expression evaluation uses the same components as the DAG `expr` operation:

- `pipeline_runtime.lang.parser`
- `pipeline_runtime.lang.eval`

In strict mode, evaluation errors become `ValidationError` issues.

---

## CLI flags ↔ processors

The CLI `run` command exposes several of these processors directly as composable flags:

- `--require-key` ↔ `require_keys`
- `--drop-path` ↔ `drop_paths`
- `--rename-path` ↔ `rename_paths`
- `--redact-path` ↔ `redact_paths`
- `--cast` ↔ `cast_fields`
- `--enrich` ↔ `enrich_expressions`

These flags are a convenience layer, not a replacement for building a registry in Python.

