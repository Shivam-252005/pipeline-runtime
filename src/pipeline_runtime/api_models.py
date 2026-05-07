from __future__ import annotations

"""Simple request/response models for the local API server.

The API server is intentionally minimal and local-first. It does not implement
authentication, multi-tenancy, or any persistence beyond what you wire in.
It is designed for:
- local demos
- integration tests
- lightweight embedding in other Python processes

This module contains shape validation for JSON bodies the server accepts.
"""

from dataclasses import dataclass
from typing import Any

from .errors import Issue, ValidationError


def _require_obj(x: Any, *, what: str) -> dict[str, Any]:
    if not isinstance(x, dict):
        raise ValidationError(f"{what} must be an object", [Issue((), f"{what} must be an object", "type_error")])
    return dict(x)


def _require_str(x: Any, *, what: str) -> str:
    if not isinstance(x, str):
        raise ValidationError(f"{what} must be a string", [Issue((), f"{what} must be a string", "type_error")])
    return x


@dataclass(frozen=True)
class RunRequest:
    config_yaml: str
    payload: dict[str, Any]
    overrides: list[str]

    @staticmethod
    def from_json(obj: Any) -> "RunRequest":
        o = _require_obj(obj, what="request")
        cfg = _require_str(o.get("config_yaml", ""), what="config_yaml")
        payload = _require_obj(o.get("payload", {}), what="payload")
        overrides_raw = o.get("overrides", [])
        if overrides_raw is None:
            overrides_raw = []
        if not isinstance(overrides_raw, list) or not all(isinstance(x, str) for x in overrides_raw):
            raise ValidationError("overrides must be list[str]", [Issue(("overrides",), "overrides must be list[str]", "type_error")])
        return RunRequest(config_yaml=cfg, payload=payload, overrides=list(overrides_raw))


@dataclass(frozen=True)
class ValidateRequest:
    schema_yaml: str
    payload: Any

    @staticmethod
    def from_json(obj: Any) -> "ValidateRequest":
        o = _require_obj(obj, what="request")
        schema = _require_str(o.get("schema_yaml", ""), what="schema_yaml")
        return ValidateRequest(schema_yaml=schema, payload=o.get("payload"))

