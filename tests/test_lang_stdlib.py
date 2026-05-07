from __future__ import annotations

from pipeline_runtime.lang import default_builtins, eval_expr, parse_expr


def test_stdlib_coalesce_and_contains() -> None:
    b = default_builtins()
    assert eval_expr(parse_expr("coalesce('', null, 0, 3)"), env={"null": None}, builtins=b) == 0
    assert eval_expr(parse_expr("contains('abc', 'b')"), env={}, builtins=b) is True


def test_stdlib_conversions() -> None:
    b = default_builtins()
    assert eval_expr(parse_expr("int('42')"), env={}, builtins=b) == 42
    assert eval_expr(parse_expr("float('1.5')"), env={}, builtins=b) == 1.5
    assert eval_expr(parse_expr("bool('false')"), env={}, builtins=b) is False

