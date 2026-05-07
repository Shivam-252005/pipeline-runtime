from __future__ import annotations

import pytest

from pipeline_runtime.processors.paths import (
    PathError,
    delete_path,
    delete_path_prune,
    ensure_no_paths_overlap,
    get_path,
    has_path,
    parse_path,
    rename_path,
    set_path,
)


def test_parse_path_accepts_dotted_and_dollar_prefix() -> None:
    assert parse_path("a.b") == ("a", "b")
    assert parse_path("$.a.b") == ("a", "b")
    assert parse_path("$a.b") == ("a", "b")


def test_parse_path_rejects_empty() -> None:
    with pytest.raises(PathError):
        parse_path("")
    with pytest.raises(PathError):
        parse_path("   ")


def test_get_set_delete_roundtrip() -> None:
    obj = {"a": {"b": 1}}
    assert get_path(obj, "a.b") == 1
    assert has_path(obj, "a.b") is True
    assert has_path(obj, "a.c") is False

    obj2 = set_path(obj, "a.c", 2)
    assert get_path(obj2, "a.c") == 2
    # original unchanged (functional update)
    assert "c" not in obj["a"]

    obj3 = delete_path(obj2, "a.b")
    assert has_path(obj3, "a.b") is False
    assert get_path(obj3, "a.c") == 2


def test_set_path_creates_intermediate_objects() -> None:
    obj = {}
    obj2 = set_path(obj, "a.b.c", 1)
    assert obj2 == {"a": {"b": {"c": 1}}}


def test_set_path_rejects_non_object_intermediate() -> None:
    with pytest.raises(PathError):
        _ = set_path({"a": 1}, "a.b", 2)


def test_delete_path_missing_is_noop() -> None:
    obj = {"a": {"b": 1}}
    assert delete_path(obj, "a.c") == obj
    assert delete_path(obj, "missing") == obj


def test_delete_path_prune_removes_empty_parents() -> None:
    obj = {"a": {"b": 1}}
    assert delete_path_prune(obj, "a.b") == {}
    # missing is still a copy (no mutation)
    out = delete_path_prune(obj, "a.c")
    assert out == obj
    assert out is not obj


def test_rename_path_moves_value() -> None:
    obj = {"user": {"email": "a@b"}}
    out = rename_path(obj, "user.email", "user.contact.email")
    assert has_path(out, "user.email") is False
    assert get_path(out, "user.contact.email") == "a@b"


def test_rename_path_missing_source_is_noop_copy() -> None:
    obj = {"a": 1}
    out = rename_path(obj, "missing", "x")
    assert out == obj
    assert out is not obj  # copy


def test_ensure_no_paths_overlap_rejects_prefixes() -> None:
    with pytest.raises(PathError):
        ensure_no_paths_overlap(["a", "a.b"])
    with pytest.raises(PathError):
        ensure_no_paths_overlap(["a.b", "a"])

