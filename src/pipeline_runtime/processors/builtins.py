from __future__ import annotations

from typing import Any, Iterable, Mapping

from ..errors import Issue, ValidationError
from ..lang import EvalError, ParseError, default_builtins, eval_expr, parse_expr
from ..core.schema import ObjectSchema
from ..core.schema_dsl import CompiledSchema, validate_with_schema
from .base import Processor, ProcessorContext
from .paths import PathError, delete_path, ensure_no_paths_overlap, get_path, normalize_keys, parse_path, rename_path, set_path


def require_keys(keys: Iterable[str]) -> Processor:
    req = list(keys)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        missing = [k for k in req if k not in payload]
        if not missing:
            return payload
        if ctx.strict:
            issues = [Issue((k,), "missing required key", "missing_key") for k in missing]
            raise ValidationError("missing required keys", issues)
        # non-strict: keep payload but annotate
        out = dict(payload)
        out.setdefault("_warnings", []).append(f"missing keys: {', '.join(missing)}")
        return out

    return _proc


def add_field(name: str, value: Any) -> Processor:
    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        out[name] = value
        return out

    return _proc


def drop_field(name: str) -> Processor:
    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        if name not in payload:
            return payload
        out = dict(payload)
        out.pop(name, None)
        return out

    return _proc


def rename_field(old: str, new: str) -> Processor:
    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        if old not in payload:
            return payload
        out = dict(payload)
        out[new] = out.pop(old)
        return out

    return _proc


def keep_keys(keys: Iterable[str]) -> Processor:
    ks = [str(k) for k in keys]

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        return {k: payload[k] for k in ks if k in payload}

    return _proc


def drop_keys(keys: Iterable[str]) -> Processor:
    ks = [str(k) for k in keys]

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        for k in ks:
            out.pop(k, None)
        return out

    return _proc


def schema_validate(schema: ObjectSchema, *, allow_extra: bool | None = None) -> Processor:
    """Validate payload against a core ObjectSchema.

    If allow_extra is provided it overrides schema.allow_extra for this processor call.
    """

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        s = schema
        if allow_extra is not None and allow_extra != schema.allow_extra:
            s = ObjectSchema(fields=schema.fields, allow_extra=allow_extra)
        return dict(s.apply(payload))

    return _proc


def schema_validate_dsl(schema: CompiledSchema) -> Processor:
    """Validate payload using the recursive schema DSL."""

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = validate_with_schema(schema, payload)
        if not isinstance(out, dict):
            raise ValidationError("schema validation failed", [Issue((), "payload must be an object", "type_error")])
        return dict(out)

    return _proc


def drop_paths(paths: Iterable[str]) -> Processor:
    ps = [str(p) for p in paths]

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        for p in ps:
            out = delete_path(out, p)
        return out

    return _proc


def rename_paths(mapping: Mapping[str, str]) -> Processor:
    mp = {str(k): str(v) for k, v in mapping.items()}
    ensure_no_paths_overlap([*mp.keys(), *mp.values()])

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        for src, dst in mp.items():
            out = rename_path(out, src, dst)
        return out

    return _proc


def select_paths(paths: Iterable[str], *, strict: bool | None = None) -> Processor:
    """Project a payload to a subset of dotted/`$.` paths.

    Returned keys are the path strings themselves (stable, explicit).
    """

    ps = [str(p) for p in paths]
    ensure_no_paths_overlap(ps)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        out: dict[str, Any] = {}
        for p in ps:
            try:
                out[p] = get_path(payload, p)
            except KeyError:
                if use_strict:
                    raise ValidationError("missing required path", [Issue(parse_path(p), "missing required path", "missing_path")])
        return out

    return _proc


def normalize_payload_keys(*, lower: bool = True, strip: bool = True) -> Processor:
    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        return normalize_keys(payload, lower=lower, strip=strip)

    return _proc


def cast_fields(mapping: Mapping[str, str], *, strict: bool | None = None) -> Processor:
    """Cast fields at dotted paths. Supported types: int, float, str, bool."""

    mp = {str(k): str(v) for k, v in mapping.items()}

    def _cast_one(v: Any, typ: str) -> Any:
        t = typ.strip().lower()
        if t == "str":
            return str(v)
        if t == "int":
            if isinstance(v, bool):
                raise TypeError("bool is not int")
            return int(v)
        if t == "float":
            if isinstance(v, bool):
                raise TypeError("bool is not float")
            return float(v)
        if t == "bool":
            if isinstance(v, bool):
                return v
            if isinstance(v, (int, float)) and v in {0, 1}:
                return bool(v)
            if isinstance(v, str):
                s = v.strip().lower()
                if s in {"1", "true", "yes", "y", "on"}:
                    return True
                if s in {"0", "false", "no", "n", "off"}:
                    return False
            raise TypeError("invalid boolean")
        raise ValueError(f"unknown cast type: {typ!r}")

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        out = dict(payload)
        issues: list[Issue] = []
        for path, typ in mp.items():
            try:
                cur = get_path(out, path)
            except KeyError:
                if use_strict:
                    issues.append(Issue(parse_path(path), "missing field for cast", "missing_path"))
                continue
            try:
                out = set_path(out, path, _cast_one(cur, typ))
            except Exception as e:
                if use_strict:
                    issues.append(Issue(parse_path(path), str(e), "cast_error"))
        if issues:
            raise ValidationError("cast failed", issues)
        return out

    return _proc


def redact_paths(paths: Iterable[str], *, replacement: Any = "***") -> Processor:
    ps = [str(p) for p in paths]
    ensure_no_paths_overlap(ps)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        for p in ps:
            try:
                _ = get_path(out, p)
            except KeyError:
                continue
            out = set_path(out, p, replacement)
        return out

    return _proc


def drop_null_paths(paths: Iterable[str], *, strict: bool | None = None) -> Processor:
    """Drop dotted paths only if their value is null/None.

    Useful when ingesting payloads with optional fields where downstream schemas
    treat explicit nulls differently from missing fields.
    """

    ps = [str(p) for p in paths]
    ensure_no_paths_overlap(ps)

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        out = dict(payload)
        issues: list[Issue] = []
        for p in ps:
            try:
                cur = get_path(out, p)
            except KeyError:
                continue
            if cur is None:
                out = delete_path(out, p)
            elif use_strict:
                issues.append(Issue(parse_path(p), "expected null to drop", "type_error"))
        if issues:
            raise ValidationError("drop-null paths failed", issues)
        return out

    return _proc


def coalesce_paths(out_path: str, sources: Iterable[str], *, strict: bool | None = None) -> Processor:
    """Set `out_path` to the first non-null value found among `sources` paths."""

    dst = str(out_path)
    srcs = [str(s) for s in sources]
    ensure_no_paths_overlap([dst, *srcs])

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        out = dict(payload)
        issues: list[Issue] = []
        found = False
        for s in srcs:
            try:
                v = get_path(out, s)
            except KeyError:
                continue
            if v is None:
                continue
            out = set_path(out, dst, v)
            found = True
            break
        if use_strict and not found:
            issues.append(Issue(parse_path(dst), "no non-null source value found", "missing_value"))
        if issues:
            raise ValidationError("coalesce failed", issues)
        return out

    return _proc


def enrich_expressions(mapping: Mapping[str, str], *, strict: bool | None = None) -> Processor:
    """Compute new values via expression language and store them at paths."""

    mp = {str(k): str(v) for k, v in mapping.items()}
    compiled: dict[str, Any] = {}
    for out_path, src in mp.items():
        try:
            compiled[out_path] = parse_expr(src.strip())
        except Exception as e:
            raise ValueError(f"invalid expression for {out_path!r}: {e}") from e
    b = default_builtins()

    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        use_strict = ctx.strict if strict is None else bool(strict)
        out = dict(payload)
        issues: list[Issue] = []
        for out_path, ast in compiled.items():
            try:
                val = eval_expr(ast, env=dict(out), builtins=b)
                out = set_path(out, out_path, val)
            except (EvalError, ParseError, PathError, TypeError) as e:
                if use_strict:
                    issues.append(Issue(parse_path(out_path), str(e), "enrich_error"))
        if issues:
            raise ValidationError("enrich failed", issues)
        return out

    return _proc

