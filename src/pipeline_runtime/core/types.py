from __future__ import annotations

from typing import Any, TypeAlias

JsonValue: TypeAlias = (
    None
    | bool
    | int
    | float
    | str
    | list["JsonValue"]
    | dict[str, "JsonValue"]
)

JsonObject: TypeAlias = dict[str, JsonValue]


def is_json_object(v: Any) -> bool:
    return isinstance(v, dict) and all(isinstance(k, str) for k in v.keys())

