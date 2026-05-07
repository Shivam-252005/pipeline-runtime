from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable


class FlattenError(ValueError):
    pass


@dataclass(frozen=True)
class FlattenOptions:
    """Options controlling flatten/unflatten behavior."""

    sep: str = "."
    keep_empty_objects: bool = False
    keep_empty_arrays: bool = False


def flatten_object(
    obj: dict[str, Any],
    *,
    options: FlattenOptions | None = None,
    prefix: str = "",
) -> dict[str, Any]:
    """Flatten a nested JSON object into a single-level mapping.

    Example:
      {"a": {"b": 1}, "c": 2} -> {"a.b": 1, "c": 2}

    Notes:
    - This supports nested dicts and lists.
    - Lists are indexed using numeric path segments: `a.0.b`.
    - This is not full JSONPath; it’s a deterministic dotted-path encoding.
    """
    opt = options or FlattenOptions()
    if not isinstance(opt.sep, str) or not opt.sep:
        raise FlattenError("sep must be a non-empty string")

    out: dict[str, Any] = {}

    def _join(p: str, part: str) -> str:
        if not p:
            return part
        return p + opt.sep + part

    def _walk(value: Any, p: str) -> None:
        if isinstance(value, dict):
            if not value:
                if opt.keep_empty_objects and p:
                    out[p] = {}
                return
            for k, v in value.items():
                if not isinstance(k, str) or not k:
                    raise FlattenError("object keys must be non-empty strings")
                _walk(v, _join(p, k) if p else (prefix + k if prefix else k))
            return

        if isinstance(value, list):
            if not value:
                if opt.keep_empty_arrays and p:
                    out[p] = []
                return
            for i, v in enumerate(value):
                _walk(v, _join(p, str(i)))
            return

        # primitive
        if not p:
            raise FlattenError("cannot flatten non-object root")
        out[p] = value

    _walk(obj, "")
    return out


def unflatten_object(flat: dict[str, Any], *, options: FlattenOptions | None = None) -> dict[str, Any]:
    """Reconstruct a nested object produced by `flatten_object`.

    This is a best-effort inverse:
    - numeric segments create list containers when possible
    - otherwise segments create object containers
    """
    opt = options or FlattenOptions()
    if not isinstance(opt.sep, str) or not opt.sep:
        raise FlattenError("sep must be a non-empty string")

    root: dict[str, Any] = {}

    def _is_int(s: str) -> bool:
        return s.isdigit()

    for key, value in flat.items():
        if not isinstance(key, str) or not key:
            raise FlattenError("flattened keys must be non-empty strings")
        parts = [p for p in key.split(opt.sep) if p]
        cur: Any = root
        for part in parts[:-1]:
            nxt: Any
            if isinstance(cur, dict):
                nxt = cur.get(part)
                if nxt is None:
                    # choose container type based on next segment
                    nxt = [] if _is_int(parts[parts.index(part) + 1]) else {}
                    cur[part] = nxt
                cur = nxt
            elif isinstance(cur, list):
                if not _is_int(part):
                    raise FlattenError(f"expected list index, got {part!r}")
                idx = int(part)
                while len(cur) <= idx:
                    cur.append(None)
                nxt = cur[idx]
                if nxt is None:
                    nxt = [] if _is_int(parts[parts.index(part) + 1]) else {}
                    cur[idx] = nxt
                cur = nxt
            else:
                raise FlattenError("invalid container while unflattening")

        last = parts[-1]
        if isinstance(cur, dict):
            cur[last] = value
        elif isinstance(cur, list):
            if not _is_int(last):
                raise FlattenError(f"expected list index, got {last!r}")
            idx = int(last)
            while len(cur) <= idx:
                cur.append(None)
            cur[idx] = value
        else:
            raise FlattenError("invalid container while setting value")

    return root

