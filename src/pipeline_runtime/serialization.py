from __future__ import annotations

import json
from typing import Any

import yaml

from .errors import Issue, ValidationError


def dumps_json(obj: Any, *, pretty: bool = False) -> str:
    if pretty:
        return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def loads_json(text: str) -> Any:
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValidationError("invalid json", [Issue((), str(e), "json_decode_error")])


def loads_yaml(text: str) -> Any:
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as e:  # type: ignore[attr-defined]
        raise ValidationError("invalid yaml", [Issue((), str(e), "yaml_error")])


def dumps_yaml(obj: Any) -> str:
    # SafeDump keeps output stable enough for tests; we avoid python tags.
    return yaml.safe_dump(obj, sort_keys=True)

