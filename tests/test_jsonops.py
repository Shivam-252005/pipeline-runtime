from __future__ import annotations

from pipeline_runtime.jsonops import (
    apply_patch_ops,
    deep_merge_objects,
    diff_objects,
    flatten_object,
    normalize_strings,
    project_paths,
    redact_strings,
    unflatten_object,
)
from pipeline_runtime.jsonops.patch import PatchOp


def test_flatten_roundtrip() -> None:
    obj = {"a": {"b": 1, "c": [2, {"d": 3}]}, "x": "y"}
    flat = flatten_object(obj)
    back = unflatten_object(flat)
    assert back["a"]["b"] == 1
    assert back["a"]["c"][0] == 2
    assert back["a"]["c"][1]["d"] == 3


def test_deep_merge() -> None:
    a = {"a": {"b": 1}, "x": 1}
    b = {"a": {"c": 2}, "x": 2}
    out = deep_merge_objects(a, b)
    assert out["a"] == {"b": 1, "c": 2}
    assert out["x"] == 2


def test_patch_ops_and_diff() -> None:
    obj = {"a": 1, "b": {"c": 2}}
    out = apply_patch_ops(obj, [PatchOp(op="set", path="b.d", value=3), PatchOp(op="delete", path="a")])
    assert "a" not in out
    assert out["b"]["d"] == 3
    d = diff_objects(obj, out)
    assert any(e.op == "delete" and e.path == "a" for e in d)


def test_project_paths() -> None:
    obj = {"a": {"b": 1, "c": 2}, "x": 9}
    out = project_paths(obj, ["a.b", "x"])
    assert out == {"a": {"b": 1}, "x": 9}


def test_string_ops() -> None:
    obj = {"s": "  Hello   World ", "nested": ["token=abc", "ok"]}
    n = normalize_strings(obj)
    assert n["s"] == "Hello World"
    r = redact_strings(obj)
    assert r["nested"][0] == "***"
