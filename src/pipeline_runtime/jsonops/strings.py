from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class StringNormalizeOptions:
    trim: bool = True
    collapse_spaces: bool = True
    to_lower: bool = False
    to_upper: bool = False


def _normalize_one(s: str, opt: StringNormalizeOptions) -> str:
    out = s
    if opt.trim:
        out = out.strip()
    if opt.collapse_spaces:
        out = re.sub(r"\s+", " ", out)
    if opt.to_lower and opt.to_upper:
        raise ValueError("cannot set both to_lower and to_upper")
    if opt.to_lower:
        out = out.lower()
    if opt.to_upper:
        out = out.upper()
    return out


def normalize_strings(value: Any, *, options: StringNormalizeOptions | None = None) -> Any:
    """Recursively normalize all string values inside JSON-like data."""
    opt = options or StringNormalizeOptions()
    if isinstance(value, str):
        return _normalize_one(value, opt)
    if isinstance(value, list):
        return [normalize_strings(v, options=opt) for v in value]
    if isinstance(value, dict):
        return {k: normalize_strings(v, options=opt) for k, v in value.items()}
    return value


@dataclass(frozen=True)
class RedactOptions:
    """Controls redaction of strings.

    Redaction is intended for logs/telemetry; it is not cryptography.
    """

    replacement: str = "***"
    # Any pattern match causes the full string to be replaced.
    patterns: tuple[str, ...] = (
        r"(?i)password\s*=",
        r"(?i)api[_-]?key",
        r"(?i)secret",
        r"(?i)token",
    )


def redact_strings(value: Any, *, options: RedactOptions | None = None) -> Any:
    """Recursively redact strings that match known secret patterns."""
    opt = options or RedactOptions()
    compiled = [re.compile(p) for p in opt.patterns]

    def _needs_redaction(s: str) -> bool:
        return any(rx.search(s) is not None for rx in compiled)

    def _walk(v: Any) -> Any:
        if isinstance(v, str):
            return opt.replacement if _needs_redaction(v) else v
        if isinstance(v, list):
            return [_walk(x) for x in v]
        if isinstance(v, dict):
            return {k: _walk(x) for k, x in v.items()}
        return v

    return _walk(value)

