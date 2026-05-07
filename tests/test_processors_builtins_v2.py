from __future__ import annotations

import pytest

from pipeline_runtime.core.schema import ObjectSchema, int_field, str_field
from pipeline_runtime.errors import ValidationError
from pipeline_runtime.processors.builtins import (
    cast_fields,
    coalesce_paths,
    drop_null_paths,
    drop_paths,
    drop_keys,
    enrich_expressions,
    keep_keys,
    normalize_payload_keys,
    redact_paths,
    rename_paths,
    schema_validate,
    select_paths,
)
from pipeline_runtime.processors.base import ProcessorContext


def test_schema_validate_applies_defaults_and_validates() -> None:
    schema = ObjectSchema(fields=(int_field("x", required=True), str_field("name", default="n")), allow_extra=True)
    proc = schema_validate(schema)
    out = proc({"x": 1}, ProcessorContext(env="dev", strict=True))
    assert out["x"] == 1
    assert out["name"] == "n"


def test_select_paths_projects_payload() -> None:
    proc = select_paths(["user.id", "$.user.email"])
    out = proc({"user": {"id": "u1", "email": "a@b"}}, ProcessorContext(env="dev", strict=True))
    assert out == {"user.id": "u1", "$.user.email": "a@b"}


def test_select_paths_strict_missing_raises() -> None:
    proc = select_paths(["a.b"])
    with pytest.raises(ValidationError):
        proc({"a": {}}, ProcessorContext(env="dev", strict=True))


def test_drop_and_rename_paths() -> None:
    payload = {"user": {"id": "u1", "email": "a@b"}, "x": 1}
    out = rename_paths({"user.email": "user.contact.email"})(payload, ProcessorContext(env="dev", strict=True))
    out = drop_paths(["user.id"])(out, ProcessorContext(env="dev", strict=True))
    assert out["user"]["contact"]["email"] == "a@b"
    assert "id" not in out["user"]


def test_keep_and_drop_keys_top_level() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    assert keep_keys(["a", "c"])({"a": 1, "b": 2}, ctx) == {"a": 1}
    assert drop_keys(["b"])({"a": 1, "b": 2}, ctx) == {"a": 1}


def test_normalize_keys_lower_strip() -> None:
    out = normalize_payload_keys()( {" X ": 1, "Y": 2}, ProcessorContext(env="dev", strict=True))
    assert out == {"x": 1, "y": 2}


def test_cast_fields() -> None:
    proc = cast_fields({"x": "int", "flag": "bool", "pi": "float"})
    out = proc({"x": "2", "flag": "true", "pi": "3.5"}, ProcessorContext(env="dev", strict=True))
    assert out == {"x": 2, "flag": True, "pi": 3.5}


def test_redact_paths_replaces_values() -> None:
    proc = redact_paths(["user.password", "token"], replacement="***")
    out = proc({"user": {"password": "secret"}, "token": "t"}, ProcessorContext(env="dev", strict=True))
    assert out["user"]["password"] == "***"
    assert out["token"] == "***"


def test_drop_null_paths_drops_only_nulls() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    proc = drop_null_paths(["a", "user.email"])
    out = proc({"a": None, "user": {"email": None, "id": "u1"}}, ctx)
    assert "a" not in out
    assert "email" not in out["user"]
    assert out["user"]["id"] == "u1"


def test_drop_null_paths_strict_rejects_non_null() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    proc = drop_null_paths(["a"])
    with pytest.raises(ValidationError):
        proc({"a": 1}, ctx)


def test_coalesce_paths_uses_first_non_null() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    proc = coalesce_paths("user.email", ["email", "user.contact.email"])
    out = proc({"email": None, "user": {"contact": {"email": "a@b"}}}, ctx)
    assert out["user"]["email"] == "a@b"


def test_coalesce_paths_strict_errors_if_none_found() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    proc = coalesce_paths("x", ["a", "b"])
    with pytest.raises(ValidationError):
        proc({"a": None}, ctx)


def test_enrich_expressions_adds_computed_fields() -> None:
    proc = enrich_expressions({"sum": "x + y", "user.id_copy": "user_id"})
    out = proc({"x": 1, "y": 2, "user_id": "u1"}, ProcessorContext(env="dev", strict=True))
    assert out["sum"] == 3
    assert out["user"]["id_copy"] == "u1"

