from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from .ast import Binary, Call, Expr, Lit, Name, Unary


class EvalError(RuntimeError):
    pass


Builtins = dict[str, Callable[..., Any]]


def eval_expr(expr: Expr, env: dict[str, Any] | None = None, builtins: Builtins | None = None) -> Any:
    env2 = dict(env or {})
    b = dict(builtins or {})
    return _eval(expr, env2, b)


def _eval(expr: Expr, env: dict[str, Any], b: Builtins) -> Any:
    if isinstance(expr, Lit):
        return expr.value
    if isinstance(expr, Name):
        if expr.ident not in env:
            raise EvalError(f"unknown name: {expr.ident}")
        return env[expr.ident]
    if isinstance(expr, Unary):
        v = _eval(expr.rhs, env, b)
        if expr.op == "-":
            return -v
        if expr.op == "not":
            return not bool(v)
        raise EvalError(f"unknown unary op: {expr.op}")
    if isinstance(expr, Binary):
        if expr.op == "and":
            return bool(_eval(expr.lhs, env, b)) and bool(_eval(expr.rhs, env, b))
        if expr.op == "or":
            return bool(_eval(expr.lhs, env, b)) or bool(_eval(expr.rhs, env, b))
        a = _eval(expr.lhs, env, b)
        c = _eval(expr.rhs, env, b)
        return _bin(expr.op, a, c)
    if isinstance(expr, Call):
        if expr.fn not in b:
            raise EvalError(f"unknown function: {expr.fn}")
        args = [_eval(a, env, b) for a in expr.args]
        return b[expr.fn](*args)
    raise EvalError(f"unknown expr: {type(expr).__name__}")


def _bin(op: str, a: Any, b: Any) -> Any:
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return a / b
    if op == "==":
        return a == b
    if op == "!=":
        return a != b
    if op == ">":
        return a > b
    if op == "<":
        return a < b
    if op == ">=":
        return a >= b
    if op == "<=":
        return a <= b
    raise EvalError(f"unknown op: {op}")

