from __future__ import annotations

"""Text processors.

These are common string utilities for payload cleanup:
- trimming and case transforms
- regex substitutions
- templating with `{field}` placeholders (top-level only)

All processors are deterministic and dependency-free.
"""

import re
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from ..errors import Issue, ValidationError
from .base import Processor, ProcessorContext
from .paths import PathError, get_path, has_path, parse_path, set_path


@dataclass(frozen=True)
class TextOptions:
    trim: bool = True
    lower: bool = False
    upper: bool = False
    collapse_spaces: bool = True


def normalize_text(path: str, *, options: TextOptions | None = None, strict: bool | None = None) -> Processor:
    p = str(path)
    opt = options or TextOptions()
    if opt.lower and opt.upper:
        raise ValueError("cannot set both lower and upper")
    space_rx = re.compile(r"\s+")

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        if not has_path(payload, p):
            return dict(payload)
        v = get_path(payload, p)
        if not isinstance(v, str):
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), "expected str", "type_error")])
            return dict(payload)
        s = v
        if opt.trim:
            s = s.strip()
        if opt.collapse_spaces:
            s = space_rx.sub(" ", s)
        if opt.lower:
            s = s.lower()
        if opt.upper:
            s = s.upper()
        return set_path(dict(payload), p, s)

    return _proc


def regex_sub(path: str, *, pattern: str, repl: str, flags: int = 0, strict: bool | None = None) -> Processor:
    p = str(path)
    rx = re.compile(pattern, flags=flags)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        if not has_path(payload, p):
            return dict(payload)
        v = get_path(payload, p)
        if not isinstance(v, str):
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), "expected str", "type_error")])
            return dict(payload)
        return set_path(dict(payload), p, rx.sub(repl, v))

    return _proc


def format_template(out: str, template: str, *, strict: bool | None = None) -> Processor:
    """Format a template using top-level payload keys.

    Placeholders use `{key}`. Missing keys:
    - strict: error
    - non-strict: replaced with empty string
    """
    out_path = str(out)
    tmpl = str(template)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        mapping: dict[str, Any] = dict(payload)
        # Best-effort: convert values to str.
        class _SafeDict(dict):
            def __missing__(self, key: str) -> str:
                if use_strict:
                    raise KeyError(key)
                return ""

        try:
            s = tmpl.format_map(_SafeDict({k: ("" if v is None else str(v)) for k, v in mapping.items()}))
        except KeyError as e:
            raise ValidationError("template missing key", [Issue(parse_path(out_path), f"missing key {e}", "missing_key")])
        return set_path(dict(payload), out_path, s)

    return _proc

