from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


class MergeError(ValueError):
    pass


@dataclass(frozen=True)
class MergeOptions:
    """Controls merge semantics."""

    # If True, nested dicts are merged recursively; otherwise override replaces.
    deep: bool = True
    # If True, lists are concatenated; otherwise override replaces.
    concat_lists: bool = False


def merge_objects(base: Mapping[str, Any], override: Mapping[str, Any], *, options: MergeOptions | None = None) -> dict[str, Any]:
    """Merge two objects. Override wins at conflicts."""
    opt = options or MergeOptions()
    out = dict(base)
    for k, v in override.items():
        out[str(k)] = v
    return out


def deep_merge_objects(
    base: Mapping[str, Any],
    override: Mapping[str, Any],
    *,
    options: MergeOptions | None = None,
) -> dict[str, Any]:
    """Deep merge two objects.

    - dict + dict: recursively merge
    - list + list: concat if concat_lists else replace
    - everything else: replace
    """
    opt = options or MergeOptions()
    if not opt.deep:
        return merge_objects(base, override, options=opt)

    def _merge(a: Any, b: Any) -> Any:
        if isinstance(a, dict) and isinstance(b, dict):
            out: dict[str, Any] = dict(a)
            for k, bv in b.items():
                if k in out:
                    out[k] = _merge(out[k], bv)
                else:
                    out[k] = bv
            return out
        if isinstance(a, list) and isinstance(b, list) and opt.concat_lists:
            return list(a) + list(b)
        return b

    return _merge(dict(base), dict(override))

