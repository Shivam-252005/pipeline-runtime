from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable

from ..errors import Issue, ValidationError
from .types import JsonObject, JsonValue


Predicate = Callable[[JsonObject], bool]
Transform = Callable[[JsonObject], JsonObject]


@dataclass(frozen=True)
class Rule:
    name: str
    when: Predicate
    then: Transform

    def apply(self, obj: JsonObject) -> JsonObject:
        if not self.when(obj):
            return obj
        return self.then(obj)


@dataclass(frozen=True)
class RuleSet:
    rules: tuple[Rule, ...]

    def names(self) -> list[str]:
        return [r.name for r in self.rules]

    def apply(self, obj: JsonObject) -> JsonObject:
        out = dict(obj)
        for r in self.rules:
            out = r.apply(out)
        return out


def require_field(name: str) -> Rule:
    def _when(obj: JsonObject) -> bool:
        return name not in obj

    def _then(obj: JsonObject) -> JsonObject:
        raise ValidationError("missing required field", [Issue((name,), "missing required field", "missing_field")])

    return Rule(name=f"require:{name}", when=_when, then=_then)


def coerce_int(name: str) -> Rule:
    def _when(obj: JsonObject) -> bool:
        return name in obj and isinstance(obj[name], str)

    def _then(obj: JsonObject) -> JsonObject:
        out = dict(obj)
        raw = out[name]
        try:
            out[name] = int(raw)  # type: ignore[arg-type]
        except Exception:
            raise ValidationError("invalid int", [Issue((name,), "invalid int", "type_error", {"value": raw})])
        return out

    return Rule(name=f"coerce_int:{name}", when=_when, then=_then)


def drop_if_null(name: str) -> Rule:
    def _when(obj: JsonObject) -> bool:
        return obj.get(name) is None

    def _then(obj: JsonObject) -> JsonObject:
        out = dict(obj)
        out.pop(name, None)
        return out

    return Rule(name=f"drop_if_null:{name}", when=_when, then=_then)

