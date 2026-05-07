from __future__ import annotations

from pipeline_runtime.processors.base import ProcessorContext
from pipeline_runtime.processors.numeric import ClampOptions, clamp_number, round_number, scale_number
from pipeline_runtime.processors.structural import merge_constants, patch
from pipeline_runtime.processors.text import TextOptions, format_template, normalize_text, regex_sub


def test_text_normalize_and_regex_and_template() -> None:
    ctx = ProcessorContext(env={}, strict=True)
    p = {"name": "  Hello   World ", "id": 7}
    out = normalize_text("name", options=TextOptions(trim=True, collapse_spaces=True, lower=True))(p, ctx)
    out = regex_sub("name", pattern="world", repl="earth", flags=0)(out, ctx)
    out = format_template("msg", "name={name} id={id}")(out, ctx)
    assert out["name"] == "hello earth"
    assert out["msg"] == "name=hello earth id=7"


def test_numeric_ops() -> None:
    ctx = ProcessorContext(env={}, strict=True)
    p = {"x": "10"}
    out = scale_number("x", factor=2)(p, ctx)
    out = clamp_number("x", options=ClampOptions(max_value=15))(out, ctx)
    out = round_number("x", ndigits=0)(out, ctx)
    assert out["x"] == 15.0


def test_structural_merge_and_patch() -> None:
    ctx = ProcessorContext(env={}, strict=True)
    p = {"a": 1, "b": {"c": 2}}
    out = merge_constants({"b": {"d": 3}})(p, ctx)
    out = patch([{"op": "set", "path": "b.e", "value": 4}, {"op": "delete", "path": "a"}])(out, ctx)
    assert "a" not in out
    assert out["b"]["d"] == 3
    assert out["b"]["e"] == 4

