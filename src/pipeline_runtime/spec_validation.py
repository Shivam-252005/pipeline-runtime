from __future__ import annotations

"""Validation helpers for pipeline specs.

`pipeline_spec.py` loads a YAML document that contains:
- application configuration (`AppConfig`)
- a list of processors, each with a name and args mapping

This module validates the processor list *structurally*:
- processor name exists in our built-in catalog
- required args exist
- args have expected shapes (best-effort)

This is intentionally not a full JSON Schema validator. The goal is to provide
actionable issues early and keep the implementation dependency-free.
"""

from dataclasses import dataclass
from typing import Any, Iterable

from .catalog import ProcessorDoc, ProcessorParam, builtin_processor_catalog
from .errors import Issue, ValidationError
from .pipeline_spec import ProcessorSpec


@dataclass(frozen=True)
class SpecIssue:
    path: tuple[str, ...]
    message: str
    code: str

    def to_issue(self) -> Issue:
        return Issue(self.path, self.message, self.code)


def _param_by_name(doc: ProcessorDoc) -> dict[str, ProcessorParam]:
    return {p.name: p for p in doc.params}


def _is_string_map(v: Any) -> bool:
    return isinstance(v, dict) and all(isinstance(k, str) and isinstance(x, str) for k, x in v.items())


def _is_string_list(v: Any) -> bool:
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


def _check_type(param: ProcessorParam, v: Any) -> bool:
    t = param.type
    if t == "any":
        return True
    if t == "string":
        return isinstance(v, str)
    if t == "int":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "float":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if t == "bool":
        return isinstance(v, bool)
    if t == "object":
        return isinstance(v, dict)
    if t == "string_list":
        return _is_string_list(v)
    if t == "string_map":
        return _is_string_map(v)
    return False


def validate_processor_spec(
    spec: ProcessorSpec,
    *,
    index: int = 0,
    catalog: list[ProcessorDoc] | None = None,
) -> list[SpecIssue]:
    """Validate a single ProcessorSpec against the built-in catalog."""
    issues: list[SpecIssue] = []
    cat = catalog or builtin_processor_catalog()
    by_name = {d.name: d for d in cat}

    if spec.op not in by_name:
        issues.append(SpecIssue(("processors", str(index), "op"), f"unknown processor {spec.op!r}", "unknown_processor"))
        return issues

    doc = by_name[spec.op]
    params = _param_by_name(doc)
    args = spec.params or {}
    if not isinstance(args, dict):
        issues.append(SpecIssue(("processors", str(index), "params"), "params must be an object", "type_error"))
        return issues

    # required args
    for p in doc.params:
        if p.required and p.name not in args:
            issues.append(
                SpecIssue(
                    ("processors", str(index), "args", p.name),
                    f"missing required arg {p.name!r}",
                    "missing_arg",
                )
            )

    # type checks
    for k, v in args.items():
        if k not in params:
            issues.append(
                SpecIssue(
                    ("processors", str(index), "params", str(k)),
                    f"unknown param {k!r} for processor {spec.op!r}",
                    "unknown_arg",
                )
            )
            continue
        p = params[k]
        if not _check_type(p, v):
            issues.append(
                SpecIssue(
                    ("processors", str(index), "params", p.name),
                    f"expected {p.type} for {p.name!r}",
                    "type_error",
                )
            )

    return issues


def validate_processor_list(specs: Iterable[ProcessorSpec], *, catalog: list[ProcessorDoc] | None = None) -> list[SpecIssue]:
    out: list[SpecIssue] = []
    for i, s in enumerate(list(specs)):
        out.extend(validate_processor_spec(s, index=i, catalog=catalog))
    return out


def raise_if_invalid(specs: Iterable[ProcessorSpec], *, catalog: list[ProcessorDoc] | None = None) -> None:
    issues = validate_processor_list(specs, catalog=catalog)
    if not issues:
        return
    raise ValidationError("invalid pipeline spec", [i.to_issue() for i in issues])

