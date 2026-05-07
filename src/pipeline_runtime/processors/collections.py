from __future__ import annotations

"""Collection-oriented processors.

These processors are intended for payloads that contain list-valued fields.
All processors follow the toolkit's core constraints:
- pure transforms (return a new object)
- deterministic output
- small, dependency-free implementation

Paths use the same dotted-path syntax as `processors.paths`.
"""

import re
from dataclasses import dataclass
from typing import Any, Callable, Iterable

from .paths import get_path, has_path, parse_path, set_path
from ..errors import Issue, ValidationError


def _ensure_list(v: Any, *, path: str) -> list[Any]:
    if isinstance(v, list):
        return v
    raise ValidationError(f"expected list at {path!r}", [Issue(tuple(parse_path(path)), "expected list", "type_error")])


def list_append(path: str, values: list[Any]) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Append values to a list at `path` (creates the list if absent)."""

    def _proc(payload: dict[str, Any]) -> dict[str, Any]:
        out = dict(payload)
        if has_path(out, path):
            cur = _ensure_list(get_path(out, path), path=path)
            out = set_path(out, path, list(cur) + list(values))
        else:
            out = set_path(out, path, list(values))
        return out

    return _proc


def list_unique(path: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """De-duplicate list items while preserving order."""

    def _proc(payload: dict[str, Any]) -> dict[str, Any]:
        cur = _ensure_list(get_path(payload, path), path=path)
        seen: set[str] = set()
        out_list: list[Any] = []
        for item in cur:
            key = repr(item)
            if key in seen:
                continue
            seen.add(key)
            out_list.append(item)
        return set_path(payload, path, out_list)

    return _proc


@dataclass(frozen=True)
class SortOptions:
    reverse: bool = False
    case_insensitive: bool = False


def list_sort_strings(path: str, *, options: SortOptions | None = None) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Sort a list of strings deterministically."""
    opt = options or SortOptions()

    def _key(s: Any) -> str:
        if not isinstance(s, str):
            raise ValidationError(f"expected list of strings at {path!r}", [Issue(tuple(parse_path(path)), "expected string", "type_error")])
        return s.lower() if opt.case_insensitive else s

    def _proc(payload: dict[str, Any]) -> dict[str, Any]:
        cur = _ensure_list(get_path(payload, path), path=path)
        out_list = sorted(list(cur), key=_key, reverse=bool(opt.reverse))
        return set_path(payload, path, out_list)

    return _proc


def list_filter_regex(path: str, pattern: str, *, strip: bool = True) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Filter a list of strings by regex.

    By default this strips each string before matching (useful for common
    whitespace-in-input scenarios).
    """
    rx = re.compile(pattern)

    def _proc(payload: dict[str, Any]) -> dict[str, Any]:
        cur = _ensure_list(get_path(payload, path), path=path)
        out_list: list[Any] = []
        for item in cur:
            if not isinstance(item, str):
                continue
            s = item.strip() if strip else item
            if rx.search(s) is None:
                continue
            out_list.append(s if strip else item)
        return set_path(payload, path, out_list)

    return _proc


def list_map_strings(path: str, *, strip: bool = True, lower: bool = False) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Map over a list of strings with simple normalization."""

    def _proc(payload: dict[str, Any]) -> dict[str, Any]:
        cur = _ensure_list(get_path(payload, path), path=path)
        out_list: list[Any] = []
        for item in cur:
            if not isinstance(item, str):
                out_list.append(item)
                continue
            s = item.strip() if strip else item
            s = s.lower() if lower else s
            out_list.append(s)
        return set_path(payload, path, out_list)

    return _proc


def list_compact(path: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Remove None/empty string items from a list."""

    def _proc(payload: dict[str, Any]) -> dict[str, Any]:
        cur = _ensure_list(get_path(payload, path), path=path)
        out_list: list[Any] = []
        for item in cur:
            if item is None:
                continue
            if isinstance(item, str) and item.strip() == "":
                continue
            out_list.append(item)
        return set_path(payload, path, out_list)

    return _proc

