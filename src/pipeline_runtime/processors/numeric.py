from __future__ import annotations

"""Numeric processors.

These processors perform small numeric transforms while keeping behavior
explicit for common messy-input cases.
"""

from dataclasses import dataclass
from typing import Any

from ..errors import Issue, ValidationError
from .base import Processor, ProcessorContext
from .paths import get_path, has_path, parse_path, set_path


def _to_number(v: Any) -> float:
    if isinstance(v, bool):
        raise TypeError("bool is not a number")
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip()
        if s == "":
            raise ValueError("empty string")
        return float(s)
    raise TypeError(f"unsupported type {type(v).__name__}")


@dataclass(frozen=True)
class ClampOptions:
    min_value: float | None = None
    max_value: float | None = None


def clamp_number(path: str, *, options: ClampOptions, strict: bool | None = None) -> Processor:
    p = str(path)
    if options.min_value is None and options.max_value is None:
        raise ValueError("clamp requires min_value or max_value")

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        if not has_path(payload, p):
            return dict(payload)
        try:
            x = _to_number(get_path(payload, p))
        except Exception as e:
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), str(e), "type_error")])
            return dict(payload)
        if options.min_value is not None and x < options.min_value:
            x = float(options.min_value)
        if options.max_value is not None and x > options.max_value:
            x = float(options.max_value)
        return set_path(dict(payload), p, x)

    return _proc


def round_number(path: str, *, ndigits: int = 0, strict: bool | None = None) -> Processor:
    p = str(path)
    n = int(ndigits)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        if not has_path(payload, p):
            return dict(payload)
        try:
            x = _to_number(get_path(payload, p))
        except Exception as e:
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), str(e), "type_error")])
            return dict(payload)
        return set_path(dict(payload), p, round(x, n))

    return _proc


def scale_number(path: str, *, factor: float, strict: bool | None = None) -> Processor:
    p = str(path)
    f = float(factor)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        if not has_path(payload, p):
            return dict(payload)
        try:
            x = _to_number(get_path(payload, p))
        except Exception as e:
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), str(e), "type_error")])
            return dict(payload)
        return set_path(dict(payload), p, x * f)

    return _proc

