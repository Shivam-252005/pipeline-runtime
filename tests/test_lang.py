from __future__ import annotations

import pytest

from pipeline_runtime.lang import EvalError, ParseError, eval_expr, parse_expr


def test_parse_and_eval_math() -> None:
    e = parse_expr("1 + 2 * 3")
    assert eval_expr(e) == 7


def test_names_and_env() -> None:
    e = parse_expr("a + 1")
    assert eval_expr(e, {"a": 2}) == 3
    with pytest.raises(EvalError):
        eval_expr(e, {})


def test_boolean_ops() -> None:
    e = parse_expr("not (a == 1) or b == 2")
    assert eval_expr(e, {"a": 1, "b": 2}) is True


def test_function_call() -> None:
    e = parse_expr("max(a, 3)")
    assert eval_expr(e, {"a": 2}, {"max": max}) == 3


def test_parse_error() -> None:
    with pytest.raises(ParseError):
        parse_expr("1 + )")

