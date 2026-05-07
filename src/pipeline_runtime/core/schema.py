from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from ..errors import Issue, ValidationError
from .types import JsonObject, JsonValue, is_json_object


class SchemaError(ValueError):
    pass


Validator = Callable[[JsonValue], JsonValue]


@dataclass(frozen=True)
class Field:
    name: str
    required: bool = False
    default: JsonValue | None = None
    validator: Validator | None = None

    def validate(self, value: JsonValue) -> JsonValue:
        if self.validator is None:
            return value
        return self.validator(value)


@dataclass(frozen=True)
class ObjectSchema:
    """A small schema system for validating dict payloads."""

    fields: tuple[Field, ...]
    allow_extra: bool = True

    def field_names(self) -> set[str]:
        return {f.name for f in self.fields}

    def apply(self, obj: Any) -> JsonObject:
        if not is_json_object(obj):
            raise ValidationError("payload must be an object", [Issue((), "payload must be an object", "type_error")])
        data: JsonObject = dict(obj)

        issues: list[Issue] = []

        by_name = {f.name: f for f in self.fields}

        # required + defaults
        for f in self.fields:
            if f.name not in data:
                if f.required and f.default is None:
                    issues.append(Issue((f.name,), "missing required field", "missing_field"))
                elif f.default is not None:
                    data[f.name] = f.default

        # validate present
        for name, value in list(data.items()):
            if name not in by_name:
                if not self.allow_extra:
                    issues.append(Issue((name,), "extra field not allowed", "extra_field"))
                continue
            try:
                data[name] = by_name[name].validate(value)
            except ValidationError as e:
                issues.extend(e.issues)
            except Exception as e:
                issues.append(Issue((name,), str(e), "validation_error"))

        if issues:
            raise ValidationError("schema validation failed", issues)
        return data


def int_field(name: str, *, required: bool = False, default: int | None = None) -> Field:
    def _v(v: JsonValue) -> JsonValue:
        if isinstance(v, bool) or not isinstance(v, int):
            raise SchemaError("expected int")
        return v

    return Field(name=name, required=required, default=default, validator=_v)


def str_field(name: str, *, required: bool = False, default: str | None = None, min_len: int | None = None) -> Field:
    def _v(v: JsonValue) -> JsonValue:
        if not isinstance(v, str):
            raise SchemaError("expected str")
        if min_len is not None and len(v) < min_len:
            raise SchemaError(f"min_len={min_len}")
        return v

    return Field(name=name, required=required, default=default, validator=_v)

