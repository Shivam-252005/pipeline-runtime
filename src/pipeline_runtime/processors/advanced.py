from __future__ import annotations

import hashlib
import re
import time
import uuid
from typing import Any, Iterable, Mapping

from ..errors import Issue, ValidationError
from ..lang import EvalError, ParseError, eval_expr, parse_expr
from .base import Processor, ProcessorContext
from .paths import PathError, delete_path, ensure_no_paths_overlap, get_path, has_path, parse_path, set_path


def default_paths(defaults: Mapping[str, Any]) -> Processor:
    """Set default values at paths if missing.

    This is useful when you want to populate missing nested keys without failing.
    """

    mp = {str(k): v for k, v in defaults.items()}
    ensure_no_paths_overlap(mp.keys())

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        for p, v in mp.items():
            if not has_path(out, p):
                out = set_path(out, p, v)
        return out

    return _proc


def require_paths(paths: Iterable[str], *, strict: bool | None = None) -> Processor:
    ps = [str(p) for p in paths]
    ensure_no_paths_overlap(ps)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        missing: list[Issue] = []
        for p in ps:
            if not has_path(payload, p):
                missing.append(Issue(parse_path(p), "missing required path", "missing_path"))
        if missing and use_strict:
            raise ValidationError("missing required paths", missing)
        return dict(payload)

    return _proc


def delete_if_present(paths: Iterable[str]) -> Processor:
    ps = [str(p) for p in paths]
    ensure_no_paths_overlap(ps)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        for p in ps:
            out = delete_path(out, p)
        return out

    return _proc


def regex_replace(path: str, *, pattern: str, repl: str, flags: int = 0, strict: bool | None = None) -> Processor:
    rx = re.compile(pattern, flags=flags)
    p = str(path)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        try:
            v = get_path(payload, p)
        except KeyError:
            if use_strict:
                raise ValidationError("missing field", [Issue(parse_path(p), "missing field", "missing_path")])
            return dict(payload)
        if not isinstance(v, str):
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), "expected str", "type_error")])
            return dict(payload)
        out = set_path(dict(payload), p, rx.sub(repl, v))
        return out

    return _proc


def split_field(path: str, *, sep: str = ",", out: str | None = None, strip: bool = True, strict: bool | None = None) -> Processor:
    p = str(path)
    out_path = str(out or p)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        try:
            v = get_path(payload, p)
        except KeyError:
            if use_strict:
                raise ValidationError("missing field", [Issue(parse_path(p), "missing field", "missing_path")])
            return dict(payload)
        if not isinstance(v, str):
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), "expected str", "type_error")])
            return dict(payload)
        parts = v.split(sep)
        if strip:
            parts = [x.strip() for x in parts]
        return set_path(dict(payload), out_path, parts)

    return _proc


def join_field(path: str, *, sep: str = ",", out: str | None = None, strict: bool | None = None) -> Processor:
    p = str(path)
    out_path = str(out or p)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        try:
            v = get_path(payload, p)
        except KeyError:
            if use_strict:
                raise ValidationError("missing field", [Issue(parse_path(p), "missing field", "missing_path")])
            return dict(payload)
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            if use_strict:
                raise ValidationError("type error", [Issue(parse_path(p), "expected list[str]", "type_error")])
            return dict(payload)
        return set_path(dict(payload), out_path, sep.join(v))

    return _proc


def stable_hash_fields(paths: Iterable[str], *, out: str = "hash", algorithm: str = "sha256", strict: bool | None = None) -> Processor:
    ps = [str(p) for p in paths]
    ensure_no_paths_overlap(ps)
    out_path = str(out)
    alg = algorithm.strip().lower()

    def _digest(data: bytes) -> str:
        if alg == "sha256":
            return hashlib.sha256(data).hexdigest()
        if alg == "sha1":
            return hashlib.sha1(data).hexdigest()
        raise ValueError(f"unknown hash algorithm: {algorithm!r}")

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        buf: list[str] = []
        issues: list[Issue] = []
        for p in ps:
            try:
                v = get_path(payload, p)
            except KeyError:
                if use_strict:
                    issues.append(Issue(parse_path(p), "missing field", "missing_path"))
                continue
            buf.append(f"{p}={repr(v)}")
        if issues:
            raise ValidationError("hash input missing fields", issues)
        digest = _digest(("\n".join(buf)).encode("utf-8"))
        return set_path(dict(payload), out_path, digest)

    return _proc


def add_uuid(path: str = "uuid") -> Processor:
    out_path = str(path)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        return set_path(dict(payload), out_path, uuid.uuid4().hex)

    return _proc


def add_timestamp_ms(path: str = "timestamp_ms") -> Processor:
    out_path = str(path)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        return set_path(dict(payload), out_path, int(time.time() * 1000))

    return _proc


def apply_expression(path: str, expr: str, *, strict: bool | None = None) -> Processor:
    out_path = str(path)
    ast = parse_expr(expr.strip())

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        try:
            val = eval_expr(ast, env=dict(payload))
        except (EvalError, ParseError) as e:
            if use_strict:
                raise ValidationError("expression failed", [Issue(parse_path(out_path), str(e), "expr_error")])
            return dict(payload)
        try:
            return set_path(dict(payload), out_path, val)
        except (PathError, TypeError) as e:
            if use_strict:
                raise ValidationError("expression output failed", [Issue(parse_path(out_path), str(e), "path_error")])
            return dict(payload)

    return _proc

