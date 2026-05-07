from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from .core.schema_dsl import CompiledSchema, SchemaSpecError, compile_schema, validate_with_schema
from .errors import Issue, ValidationError
from .serialization import loads_json, loads_yaml
from .storage.jsonl import JsonlReader


class PayloadSchemaError(ValueError):
    pass


@dataclass(frozen=True)
class ValidationSummary:
    ok: bool
    rows: int
    errors: int


def load_payload_schema_from_yaml_text(yaml_text: str) -> CompiledSchema:
    raw = loads_yaml(yaml_text)
    if raw is None:
        raise PayloadSchemaError("schema file is empty")
    try:
        return compile_schema(raw)
    except SchemaSpecError as e:
        raise PayloadSchemaError(str(e)) from e


def load_payload_schema(path: Path) -> CompiledSchema:
    return load_payload_schema_from_yaml_text(path.read_text(encoding="utf-8"))


def validate_payload_obj(schema: CompiledSchema, obj: Any) -> dict[str, Any]:
    out = validate_with_schema(schema, obj)
    if not isinstance(out, dict):
        raise ValidationError("payload must be an object", [Issue((), "payload must be an object", "type_error")])
    return dict(out)


def validate_payload_json(schema: CompiledSchema, payload_json: str) -> dict[str, Any]:
    obj = loads_json(payload_json)
    return validate_payload_obj(schema, obj)


def validate_jsonl_file(schema: CompiledSchema, path: Path, *, limit: int | None = None) -> ValidationSummary:
    rows = 0
    errors = 0
    for row in JsonlReader(path).iter_rows():
        rows += 1
        try:
            _ = validate_payload_obj(schema, row)
        except ValidationError:
            errors += 1
        if limit is not None and rows >= limit:
            break
    return ValidationSummary(ok=errors == 0, rows=rows, errors=errors)

