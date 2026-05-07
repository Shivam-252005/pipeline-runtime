from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .config import AppConfig


def app_config_json_schema() -> dict[str, Any]:
    """A small JSON Schema for AppConfig (human-facing, not exhaustive)."""
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "AppConfig",
        "type": "object",
        "properties": {
            "env": {"type": "string", "default": "dev"},
            "cache": {
                "type": "object",
                "properties": {"ttl_sec": {"type": "integer", "minimum": 0, "default": 30}},
                "required": [],
                "additionalProperties": True,
            },
            "strict": {"type": "boolean", "default": True},
            "include": {
                "description": "Optional list of config files to include (loaded first).",
                "anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}],
            },
        },
        "required": [],
        "additionalProperties": True,
    }


def app_config_to_dict(cfg: AppConfig) -> dict[str, Any]:
    """Serialize AppConfig back into a YAML-like mapping."""
    d = asdict(cfg)
    # represent cache_ttl_sec in the same nested shape used by the YAML schema
    ttl = int(d.pop("cache_ttl_sec"))
    d["cache"] = {"ttl_sec": ttl}
    return d

