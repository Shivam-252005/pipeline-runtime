from __future__ import annotations

import pytest

from pipeline_runtime.core.schema_dsl import SchemaSpecError, compile_schema, validate_with_schema
from pipeline_runtime.errors import ValidationError


def test_compile_and_validate_object_with_nested_fields() -> None:
    schema = compile_schema(
        {
            "type": "object",
            "allow_extra": False,
            "fields": [
                {"name": "x", "type": "int", "required": True},
                {"name": "user", "schema": {"type": "object", "fields": [{"name": "id", "type": "str", "required": True}]}},
            ],
        }
    )
    out = validate_with_schema(schema, {"x": 1, "user": {"id": "u1"}})
    assert out == {"x": 1, "user": {"id": "u1"}}


def test_schema_enum_and_pattern() -> None:
    schema = compile_schema(
        {
            "type": "object",
            "allow_extra": True,
            "fields": [
                {"name": "env", "type": "str", "enum": ["dev", "prod"]},
                {"name": "email", "type": "str", "pattern": "@"},
            ],
        }
    )
    out = validate_with_schema(schema, {"env": "dev", "email": "a@b"})
    assert out["env"] == "dev"
    with pytest.raises(ValidationError):
        _ = validate_with_schema(schema, {"env": "staging", "email": "a@b"})


def test_schema_array_items() -> None:
    schema = compile_schema({"type": "array", "items": {"type": "int"}, "min_items": 1})
    assert validate_with_schema(schema, [1, 2]) == [1, 2]
    with pytest.raises(ValidationError):
        _ = validate_with_schema(schema, [])


def test_invalid_spec_rejected() -> None:
    with pytest.raises(SchemaSpecError):
        _ = compile_schema({"type": ""})

