from __future__ import annotations

"""Structural processors.

These processors help reshape payload objects:
- flatten/unflatten objects
- deep merge of constant overrides
- apply patch operations

Internally these delegate to `pipeline_runtime.jsonops`.
"""

from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from ..jsonops import deep_merge_objects, flatten_object, unflatten_object
from ..jsonops.patch import PatchOp, apply_patch_ops
from .base import Processor, ProcessorContext


def flatten(*, out: str = "flat", sep: str = ".") -> Processor:
    """Flatten entire payload under `out`."""
    out_key = str(out)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        flat = flatten_object(dict(payload), options=None)
        out = dict(payload)
        out[out_key] = flat
        return out

    return _proc


def unflatten(path: str, *, out: str = "", sep: str = ".") -> Processor:
    """Unflatten an object at `path` into `out` (or replace root if out is empty)."""
    p = str(path)
    out_key = str(out)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        flat = payload.get(p)
        if not isinstance(flat, dict):
            return dict(payload)
        rebuilt = unflatten_object(dict(flat))
        if not out_key:
            if isinstance(rebuilt, dict):
                return rebuilt
            return dict(payload)
        out2 = dict(payload)
        out2[out_key] = rebuilt
        return out2

    return _proc


def merge_constants(overrides: Mapping[str, Any]) -> Processor:
    """Deep merge a constant mapping into the payload (override wins)."""
    ov = dict(overrides)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        return deep_merge_objects(dict(payload), ov)

    return _proc


def patch(ops: Iterable[Mapping[str, Any]], *, strict: bool | None = None) -> Processor:
    """Apply patch ops with `set/delete/rename` semantics."""
    parsed: list[PatchOp] = []
    for i, raw in enumerate(list(ops)):
        if not isinstance(raw, dict):
            raise ValueError(f"patch ops[{i}] must be an object")
        op = str(raw.get("op", "")).strip()
        path = str(raw.get("path", "")).strip()
        if not op or not path:
            raise ValueError(f"patch ops[{i}] requires op and path")
        if op == "set":
            parsed.append(PatchOp(op="set", path=path, value=raw.get("value")))
        elif op == "delete":
            parsed.append(PatchOp(op="delete", path=path))
        elif op == "rename":
            dst = raw.get("dst")
            if not isinstance(dst, str) or not dst:
                raise ValueError(f"patch ops[{i}] rename requires dst")
            parsed.append(PatchOp(op="rename", path=path, dst=dst))
        else:
            raise ValueError(f"unknown patch op: {op!r}")

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        return apply_patch_ops(dict(payload), parsed, strict=use_strict)

    return _proc

