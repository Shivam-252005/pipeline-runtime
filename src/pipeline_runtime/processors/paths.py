from __future__ import annotations

from typing import Any, Iterable


class PathError(ValueError):
    pass


def parse_path(path: str) -> tuple[str, ...]:
    """Parse a dotted path like `user.id` or `$.user.id` into parts.

    This intentionally keeps the syntax small and dependency-free (not full JSONPath).
    """
    p = path.strip()
    if not p:
        raise PathError("path must be non-empty")
    if p.startswith("$."):
        p = p[2:]
    if p.startswith("$"):
        p = p[1:]
    p = p.lstrip(".")
    if not p:
        return ()
    parts = tuple(part for part in p.split(".") if part)
    if not all(parts):
        raise PathError(f"invalid path: {path!r}")
    return parts


def get_path(obj: dict[str, Any], path: str) -> Any:
    cur: Any = obj
    for part in parse_path(path):
        if not isinstance(cur, dict) or part not in cur:
            raise KeyError(path)
        cur = cur[part]
    return cur


def has_path(obj: dict[str, Any], path: str) -> bool:
    try:
        get_path(obj, path)
        return True
    except Exception:
        return False


def set_path(obj: dict[str, Any], path: str, value: Any) -> dict[str, Any]:
    parts = parse_path(path)
    if not parts:
        if not isinstance(value, dict):
            raise PathError("cannot set root to non-object")
        return dict(value)

    out = dict(obj)
    cur_out: dict[str, Any] = out
    cur_in: Any = obj
    for part in parts[:-1]:
        nxt_in: Any = None
        if isinstance(cur_in, dict):
            nxt_in = cur_in.get(part)
        if nxt_in is None:
            nxt_in = {}
        if not isinstance(nxt_in, dict):
            raise PathError(f"path segment {part!r} is not an object")
        nxt_out = dict(nxt_in)
        cur_out[part] = nxt_out
        cur_out = nxt_out
        cur_in = nxt_in
    cur_out[parts[-1]] = value
    return out


def delete_path(obj: dict[str, Any], path: str) -> dict[str, Any]:
    parts = parse_path(path)
    if not parts:
        return {}
    # copy-on-write down the path so we don't mutate shared nested objects
    out = dict(obj)
    cur_out: dict[str, Any] = out
    cur_in: Any = obj
    for part in parts[:-1]:
        if not isinstance(cur_in, dict) or part not in cur_in:
            return out
        nxt_in = cur_in[part]
        if not isinstance(nxt_in, dict):
            return out
        nxt_out = dict(nxt_in)
        cur_out[part] = nxt_out
        cur_out = nxt_out
        cur_in = nxt_in
    cur_out.pop(parts[-1], None)
    return out


def rename_path(obj: dict[str, Any], src: str, dst: str) -> dict[str, Any]:
    if src == dst:
        return dict(obj)
    if not has_path(obj, src):
        return dict(obj)
    val = get_path(obj, src)
    out = delete_path(obj, src)
    out = set_path(out, dst, val)
    return out


def normalize_keys(obj: dict[str, Any], *, lower: bool = True, strip: bool = True) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in obj.items():
        nk = k
        if strip:
            nk = nk.strip()
        if lower:
            nk = nk.lower()
        out[nk] = v
    return out


def delete_path_prune(obj: dict[str, Any], path: str) -> dict[str, Any]:
    """Delete a path and prune empty parent objects.

    Example: deleting `a.b` from `{"a": {"b": 1}}` yields `{}`.
    """

    parts = parse_path(path)
    if not parts:
        return {}

    # Walk down to see if the full path exists as nested dicts.
    cur: Any = obj
    stack: list[tuple[dict[str, Any], str]] = []
    for part in parts[:-1]:
        if not isinstance(cur, dict) or part not in cur or not isinstance(cur[part], dict):
            return dict(obj)
        stack.append((cur, part))
        cur = cur[part]
    if not isinstance(cur, dict) or parts[-1] not in cur:
        return dict(obj)

    # Copy-on-write down the path.
    out = dict(obj)
    cur_out: dict[str, Any] = out
    cur_in: Any = obj
    out_stack: list[tuple[dict[str, Any], str]] = []
    for part in parts[:-1]:
        nxt_in = cur_in[part]
        nxt_out = dict(nxt_in)
        cur_out[part] = nxt_out
        out_stack.append((cur_out, part))
        cur_out = nxt_out
        cur_in = nxt_in

    cur_out.pop(parts[-1], None)

    # Prune empty dicts back up.
    for parent, key in reversed(out_stack):
        child = parent.get(key)
        if isinstance(child, dict) and not child:
            parent.pop(key, None)
        else:
            break
    return out


def ensure_no_paths_overlap(paths: Iterable[str]) -> None:
    """Reject ambiguous path lists (e.g. `a` and `a.b`)."""
    parts = [parse_path(p) for p in paths]
    as_str = [".".join(p) for p in parts]
    for i, a in enumerate(parts):
        for j, b in enumerate(parts):
            if i == j:
                continue
            if len(a) <= len(b) and b[: len(a)] == a:
                raise PathError(f"overlapping paths: {as_str[i]!r} and {as_str[j]!r}")

