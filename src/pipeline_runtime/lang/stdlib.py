from __future__ import annotations

"""Standard library for the mini expression language.

The expression language intentionally supports a small syntax surface (see
`lang/parser.py`). This module provides a *standard* set of functions that are
useful for data pipelines, while keeping evaluation deterministic.

Notes:
- Functions should be pure and side-effect free.
- Where the host language behavior is surprising (e.g. bool("0") is True),
  we prefer explicit conversions.
"""

import json
import time
import uuid
from dataclasses import dataclass
from typing import Any, Callable

from .eval import Builtins


def _to_bool(x: Any) -> bool:
    if isinstance(x, bool):
        return x
    if x is None:
        return False
    if isinstance(x, (int, float)):
        return x != 0
    if isinstance(x, str):
        s = x.strip().lower()
        if s in {"true", "t", "yes", "y", "1"}:
            return True
        if s in {"false", "f", "no", "n", "0", ""}:
            return False
    return bool(x)


def _to_int(x: Any) -> int:
    if isinstance(x, bool):
        return 1 if x else 0
    if isinstance(x, int):
        return x
    if isinstance(x, float):
        return int(x)
    if isinstance(x, str):
        s = x.strip()
        if s == "":
            raise ValueError("cannot int('')")
        return int(s, 10)
    raise TypeError(f"cannot convert {type(x).__name__} to int")


def _to_float(x: Any) -> float:
    if isinstance(x, bool):
        return 1.0 if x else 0.0
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, str):
        s = x.strip()
        if s == "":
            raise ValueError("cannot float('')")
        return float(s)
    raise TypeError(f"cannot convert {type(x).__name__} to float")


def _to_str(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, str):
        return x
    return str(x)


def _coalesce(*xs: Any) -> Any:
    for x in xs:
        if x is None:
            continue
        if isinstance(x, str) and x == "":
            continue
        return x
    return None


def _contains(haystack: Any, needle: Any) -> bool:
    if isinstance(haystack, str):
        return str(needle) in haystack
    if isinstance(haystack, list):
        return needle in haystack
    if isinstance(haystack, dict):
        return needle in haystack
    return False


def _get(obj: Any, key: Any, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(str(key), default)
    return default


def _json_dumps(x: Any) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def _json_loads(s: Any) -> Any:
    if not isinstance(s, str):
        raise TypeError("json_loads expects a string")
    return json.loads(s)


def default_builtins() -> Builtins:
    """Return the default builtins dictionary."""
    return {
        "bool": _to_bool,
        "int": _to_int,
        "float": _to_float,
        "str": _to_str,
        "len": lambda x: len(x),  # noqa: E731
        "lower": lambda s: _to_str(s).lower(),  # noqa: E731
        "upper": lambda s: _to_str(s).upper(),  # noqa: E731
        "strip": lambda s: _to_str(s).strip(),  # noqa: E731
        "replace": lambda s, a, b: _to_str(s).replace(_to_str(a), _to_str(b)),  # noqa: E731
        "startswith": lambda s, p: _to_str(s).startswith(_to_str(p)),  # noqa: E731
        "endswith": lambda s, p: _to_str(s).endswith(_to_str(p)),  # noqa: E731
        "contains": _contains,
        "coalesce": _coalesce,
        "get": _get,
        "now_ms": lambda: int(time.time() * 1000),  # noqa: E731
        "uuid4": lambda: uuid.uuid4().hex,  # noqa: E731
        "json_dumps": _json_dumps,
        "json_loads": _json_loads,
    }

