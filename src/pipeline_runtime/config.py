from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import yaml

from .errors import Issue, ValidationError
from .utils import deep_merge


@dataclass(frozen=True)
class AppConfig:
    env: str
    cache_ttl_sec: int
    strict: bool


def _parse_bool(v: str) -> bool:
    v2 = v.strip().lower()
    if v2 in {"1", "true", "yes", "y", "on"}:
        return True
    if v2 in {"0", "false", "no", "n", "off"}:
        return False
    raise ValueError(f"invalid boolean: {v!r}")


def load_config(*, yaml_text: str, env_prefix: str = "SCC_") -> AppConfig:
    """Load YAML config and apply env var overrides.

    Expected YAML schema:
      env: str
      cache:
        ttl_sec: int
      strict: bool
    """
    raw = yaml.safe_load(yaml_text)
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValidationError("config must be a mapping", [Issue((), "config must be a mapping", "type_error")])

    overrides: dict[str, Any] = {}
    for k, v in os.environ.items():
        if not k.startswith(env_prefix):
            continue
        # SCC_CACHE__TTL_SEC=60  -> cache.ttl_sec = 60
        path = k[len(env_prefix) :].lower().split("__")
        cur = overrides
        for part in path[:-1]:
            cur = cur.setdefault(part, {})
        cur[path[-1]] = v

    merged = deep_merge(raw, overrides)

    issues: list[Issue] = []

    env = merged.get("env", "dev")
    if not isinstance(env, str):
        issues.append(Issue(("env",), "env must be a string", "type_error"))

    cache = merged.get("cache", {})
    ttl = None
    if isinstance(cache, dict):
        ttl = cache.get("ttl_sec", 30)
    if isinstance(ttl, str):
        try:
            ttl = int(ttl)
        except ValueError:
            issues.append(Issue(("cache", "ttl_sec"), "ttl_sec must be int", "type_error"))
    if not isinstance(ttl, int) or ttl < 0:
        issues.append(Issue(("cache", "ttl_sec"), "ttl_sec must be a non-negative int", "value_error"))

    strict = merged.get("strict", True)
    if isinstance(strict, str):
        try:
            strict = _parse_bool(strict)
        except ValueError:
            issues.append(Issue(("strict",), "strict must be boolean", "type_error"))
    if not isinstance(strict, bool):
        issues.append(Issue(("strict",), "strict must be boolean", "type_error"))

    if issues:
        raise ValidationError("invalid config", issues)

    return AppConfig(env=env, cache_ttl_sec=ttl, strict=strict)

