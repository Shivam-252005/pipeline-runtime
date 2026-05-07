from __future__ import annotations

import pytest

from pipeline_runtime.errors import ValidationError
from pipeline_runtime.processors import add_field, drop_field, rename_field, require_keys
from pipeline_runtime.processors.base import ProcessorContext


def test_add_field() -> None:
    p = add_field("x", 1)
    out = p({"a": 1}, ProcessorContext(env="dev", strict=True))
    assert out["x"] == 1 and out["a"] == 1


def test_drop_field_missing_is_noop() -> None:
    p = drop_field("x")
    out = p({"a": 1}, ProcessorContext(env="dev", strict=True))
    assert out == {"a": 1}


def test_rename_field() -> None:
    p = rename_field("a", "b")
    out = p({"a": 1}, ProcessorContext(env="dev", strict=True))
    assert out == {"b": 1}


def test_require_keys_strict_raises() -> None:
    p = require_keys(["a", "b"])
    with pytest.raises(ValidationError):
        p({"a": 1}, ProcessorContext(env="dev", strict=True))


def test_require_keys_non_strict_warns() -> None:
    p = require_keys(["a", "b"])
    out = p({"a": 1}, ProcessorContext(env="dev", strict=False))
    assert "_warnings" in out

