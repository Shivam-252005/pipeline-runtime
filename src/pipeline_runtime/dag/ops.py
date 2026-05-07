from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from .errors import DagError
from .spec import NodeSpec


OpFn = Callable[[dict[str, Any], dict[str, Any], NodeSpec], dict[str, Any]]


@dataclass
class OpRegistry:
    _ops: dict[str, OpFn]

    def __init__(self) -> None:
        self._ops = {}

    def register(self, name: str, fn: OpFn) -> None:
        self._ops[name] = fn

    def get(self, name: str) -> OpFn:
        return self._ops[name]

    def has(self, name: str) -> bool:
        return name in self._ops

    def names(self) -> list[str]:
        return sorted(self._ops.keys())


def default_ops() -> OpRegistry:
    r = OpRegistry()

    def noop(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        return dict(payload)

    def const(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        out = dict(payload)
        name = str(spec.params.get("name", spec.id))
        out[name] = spec.params.get("value")
        return out

    def select(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        keys = spec.params.get("keys", [])
        if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
            raise TypeError("select.keys must be list[str]")
        return {k: payload[k] for k in keys if k in payload}

    def merge(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        extra = spec.params.get("extra", {})
        if extra is None:
            extra = {}
        if not isinstance(extra, dict):
            raise TypeError("merge.extra must be an object")
        return {**payload, **extra}

    def drop_keys(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        keys = spec.params.get("keys", [])
        if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
            raise TypeError("drop_keys.keys must be list[str]")
        out = dict(payload)
        for k in keys:
            out.pop(k, None)
        return out

    def rename_keys(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        mapping = spec.params.get("mapping", {})
        if not isinstance(mapping, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in mapping.items()):
            raise TypeError("rename_keys.mapping must be object[str,str]")
        out = dict(payload)
        for src, dst in mapping.items():
            if src in out:
                out[dst] = out.pop(src)
        return out

    def assert_(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        cond = spec.params.get("cond")
        if not isinstance(cond, bool):
            raise TypeError("assert.cond must be boolean")
        if not cond:
            msg = spec.params.get("message", "assertion failed")
            raise DagError(str(msg))
        return dict(payload)

    def add(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        a = spec.params.get("a")
        b = spec.params.get("b")
        out_key = str(spec.params.get("out", "sum"))
        if not isinstance(a, str) or not isinstance(b, str):
            raise TypeError("add.a/add.b must be field names")
        va = payload.get(a, 0)
        vb = payload.get(b, 0)
        if isinstance(va, bool) or isinstance(vb, bool) or not isinstance(va, (int, float)) or not isinstance(vb, (int, float)):
            raise TypeError("add operands must be numbers")
        out = dict(payload)
        out[out_key] = va + vb
        return out

    def mul(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        a = spec.params.get("a")
        b = spec.params.get("b")
        out_key = str(spec.params.get("out", "product"))
        if not isinstance(a, str) or not isinstance(b, str):
            raise TypeError("mul.a/mul.b must be field names")
        va = payload.get(a, 1)
        vb = payload.get(b, 1)
        if isinstance(va, bool) or isinstance(vb, bool) or not isinstance(va, (int, float)) or not isinstance(vb, (int, float)):
            raise TypeError("mul operands must be numbers")
        out = dict(payload)
        out[out_key] = va * vb
        return out

    def expr(payload: dict[str, Any], meta: dict[str, Any], spec: NodeSpec) -> dict[str, Any]:
        from ..lang import EvalError, ParseError, eval_expr, parse_expr

        src = spec.params.get("source")
        if not isinstance(src, str) or not src.strip():
            raise TypeError("expr.source must be a non-empty string")
        out_key = str(spec.params.get("out", "result"))
        try:
            ast = parse_expr(src.strip())
            val = eval_expr(ast, env=dict(payload))
        except (EvalError, ParseError) as e:
            raise DagError(f"expr failed: {e}") from e
        out = dict(payload)
        out[out_key] = val
        return out

    r.register("noop", noop)
    r.register("const", const)
    r.register("select", select)
    r.register("merge", merge)
    r.register("drop_keys", drop_keys)
    r.register("rename_keys", rename_keys)
    r.register("assert", assert_)
    r.register("add", add)
    r.register("mul", mul)
    r.register("expr", expr)
    return r

