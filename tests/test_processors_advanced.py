from __future__ import annotations

import re

import pytest

from pipeline_runtime.errors import ValidationError
from pipeline_runtime.processors.advanced import (
    add_uuid,
    apply_expression,
    default_paths,
    join_field,
    regex_replace,
    require_paths,
    split_field,
    stable_hash_fields,
)
from pipeline_runtime.processors.base import ProcessorContext


def test_default_paths_sets_missing() -> None:
    proc = default_paths({"a.b": 1, "x": 2})
    out = proc({"a": {}}, ProcessorContext(env="dev", strict=True))
    assert out["a"]["b"] == 1
    assert out["x"] == 2


def test_require_paths_strict() -> None:
    proc = require_paths(["a.b"])
    with pytest.raises(ValidationError):
        proc({"a": {}}, ProcessorContext(env="dev", strict=True))


def test_regex_replace() -> None:
    proc = regex_replace("email", pattern=r"@.*$", repl="@example.com")
    out = proc({"email": "a@b.com"}, ProcessorContext(env="dev", strict=True))
    assert out["email"] == "a@example.com"


def test_split_and_join() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    out = split_field("tags", sep=",")({"tags": "a, b"}, ctx)
    assert out["tags"] == ["a", "b"]
    out2 = join_field("tags", sep="|")(out, ctx)
    assert out2["tags"] == "a|b"


def test_stable_hash_fields_adds_hash() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    out = stable_hash_fields(["a", "b"], out="h")({"a": 1, "b": 2}, ctx)
    assert re.fullmatch(r"[0-9a-f]{64}", out["h"])


def test_add_uuid_sets_value() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    out = add_uuid("id")({}, ctx)
    assert re.fullmatch(r"[0-9a-f]{32}", out["id"])


def test_apply_expression_sets_output() -> None:
    ctx = ProcessorContext(env="dev", strict=True)
    out = apply_expression("sum", "x + y")({"x": 1, "y": 2}, ctx)
    assert out["sum"] == 3

