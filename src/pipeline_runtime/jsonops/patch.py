from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Literal

from ..processors.paths import delete_path, get_path, set_path


Op = Literal["set", "delete", "rename"]


class PatchError(ValueError):
    pass


@dataclass(frozen=True)
class PatchOp:
    op: Op
    path: str
    value: Any | None = None
    dst: str | None = None


def apply_patch_ops(obj: dict[str, Any], ops: Iterable[PatchOp], *, strict: bool = False) -> dict[str, Any]:
    """Apply a sequence of patch operations to an object."""
    out = dict(obj)
    for op in ops:
        if op.op == "set":
            if op.value is None:
                raise PatchError("set op requires value")
            out = set_path(out, op.path, op.value)
            continue
        if op.op == "delete":
            if strict and op.path and op.path not in {"$", "$."}:
                # strict delete: require the path to exist
                _ = get_path(out, op.path)
            out = delete_path(out, op.path)
            continue
        if op.op == "rename":
            if not op.dst:
                raise PatchError("rename op requires dst")
            if strict:
                val = get_path(out, op.path)
            else:
                try:
                    val = get_path(out, op.path)
                except KeyError:
                    continue
            out = delete_path(out, op.path)
            out = set_path(out, op.dst, val)
            continue
        raise PatchError(f"unknown op {op.op!r}")
    return out


@dataclass(frozen=True)
class DiffEntry:
    path: str
    op: Op
    before: Any | None = None
    after: Any | None = None


def diff_objects(a: dict[str, Any], b: dict[str, Any], *, prefix: str = "") -> list[DiffEntry]:
    """Return a deterministic list of differences between objects.

    This is a structural diff:
    - dict keys are compared
    - list indices are compared
    - primitives are compared by equality
    """
    out: list[DiffEntry] = []

    def _join(p: str, part: str) -> str:
        return part if not p else p + "." + part

    def _walk(x: Any, y: Any, p: str) -> None:
        if isinstance(x, dict) and isinstance(y, dict):
            keys = sorted(set(x.keys()) | set(y.keys()))
            for k in keys:
                if k not in x:
                    out.append(DiffEntry(path=_join(p, k), op="set", before=None, after=y[k]))
                    continue
                if k not in y:
                    out.append(DiffEntry(path=_join(p, k), op="delete", before=x[k], after=None))
                    continue
                _walk(x[k], y[k], _join(p, k))
            return
        if isinstance(x, list) and isinstance(y, list):
            n = max(len(x), len(y))
            for i in range(n):
                ip = _join(p, str(i))
                if i >= len(x):
                    out.append(DiffEntry(path=ip, op="set", before=None, after=y[i]))
                    continue
                if i >= len(y):
                    out.append(DiffEntry(path=ip, op="delete", before=x[i], after=None))
                    continue
                _walk(x[i], y[i], ip)
            return
        if x != y:
            out.append(DiffEntry(path=p or prefix or "", op="set", before=x, after=y))

    _walk(a, b, prefix)
    return out

