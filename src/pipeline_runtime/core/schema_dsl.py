from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Iterable

from ..errors import Issue, ValidationError
from .types import JsonObject, JsonValue, is_json_object


class SchemaSpecError(ValueError):
    pass


@dataclass(frozen=True)
class CompiledSchema:
    """A compiled recursive schema validator.

    This is a small, dependency-free alternative to full JSON Schema.
    """

    def apply(self, value: Any, *, path: tuple[str, ...] = ()) -> JsonValue:
        raise NotImplementedError


@dataclass(frozen=True)
class PrimitiveSchema(CompiledSchema):
    typ: str  # int|float|bool|str|any
    enum: tuple[JsonValue, ...] = ()
    min_len: int | None = None
    max_len: int | None = None
    pattern: str | None = None
    min_value: float | None = None
    max_value: float | None = None

    def apply(self, value: Any, *, path: tuple[str, ...] = ()) -> JsonValue:
        t = self.typ
        v: JsonValue
        if t == "any":
            v = value  # type: ignore[assignment]
        elif t == "int":
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValidationError("schema validation failed", [Issue(path, "expected int", "type_error")])
            v = value
        elif t == "float":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValidationError("schema validation failed", [Issue(path, "expected float", "type_error")])
            v = float(value)
        elif t == "bool":
            if not isinstance(value, bool):
                raise ValidationError("schema validation failed", [Issue(path, "expected bool", "type_error")])
            v = value
        elif t == "str":
            if not isinstance(value, str):
                raise ValidationError("schema validation failed", [Issue(path, "expected str", "type_error")])
            if self.min_len is not None and len(value) < self.min_len:
                raise ValidationError("schema validation failed", [Issue(path, f"min_len={self.min_len}", "value_error")])
            if self.max_len is not None and len(value) > self.max_len:
                raise ValidationError("schema validation failed", [Issue(path, f"max_len={self.max_len}", "value_error")])
            if self.pattern is not None and re.search(self.pattern, value) is None:
                raise ValidationError("schema validation failed", [Issue(path, f"pattern={self.pattern}", "value_error")])
            v = value
        else:
            raise SchemaSpecError(f"unknown primitive type: {t!r}")

        if self.min_value is not None:
            if isinstance(v, (int, float)) and float(v) < float(self.min_value):
                raise ValidationError("schema validation failed", [Issue(path, f"min={self.min_value}", "value_error")])
        if self.max_value is not None:
            if isinstance(v, (int, float)) and float(v) > float(self.max_value):
                raise ValidationError("schema validation failed", [Issue(path, f"max={self.max_value}", "value_error")])

        if self.enum:
            if v not in self.enum:
                raise ValidationError("schema validation failed", [Issue(path, "value not in enum", "enum_error")])
        return v


@dataclass(frozen=True)
class ArraySchema(CompiledSchema):
    items: CompiledSchema
    min_items: int | None = None
    max_items: int | None = None

    def apply(self, value: Any, *, path: tuple[str, ...] = ()) -> JsonValue:
        if not isinstance(value, list):
            raise ValidationError("schema validation failed", [Issue(path, "expected array", "type_error")])
        if self.min_items is not None and len(value) < self.min_items:
            raise ValidationError("schema validation failed", [Issue(path, f"min_items={self.min_items}", "value_error")])
        if self.max_items is not None and len(value) > self.max_items:
            raise ValidationError("schema validation failed", [Issue(path, f"max_items={self.max_items}", "value_error")])
        out: list[JsonValue] = []
        issues: list[Issue] = []
        for i, item in enumerate(value):
            try:
                out.append(self.items.apply(item, path=(*path, str(i))))
            except ValidationError as e:
                issues.extend(e.issues)
        if issues:
            raise ValidationError("schema validation failed", issues)
        return out


@dataclass(frozen=True)
class ObjectField:
    name: str
    schema: CompiledSchema
    required: bool = False
    default: JsonValue | None = None


@dataclass(frozen=True)
class ObjectSchema(CompiledSchema):
    fields: tuple[ObjectField, ...]
    allow_extra: bool = True

    def apply(self, value: Any, *, path: tuple[str, ...] = ()) -> JsonValue:
        if not is_json_object(value):
            raise ValidationError("schema validation failed", [Issue(path, "expected object", "type_error")])
        obj: JsonObject = dict(value)
        issues: list[Issue] = []
        by_name = {f.name: f for f in self.fields}

        # required + defaults
        for f in self.fields:
            if f.name not in obj:
                if f.required and f.default is None:
                    issues.append(Issue((*path, f.name), "missing required field", "missing_field"))
                elif f.default is not None:
                    obj[f.name] = f.default

        # validate
        out: JsonObject = {}
        for k, v in obj.items():
            if k not in by_name:
                if not self.allow_extra:
                    issues.append(Issue((*path, k), "extra field not allowed", "extra_field"))
                    continue
                out[k] = v
                continue
            try:
                out[k] = by_name[k].schema.apply(v, path=(*path, k))
            except ValidationError as e:
                issues.extend(e.issues)
        if issues:
            raise ValidationError("schema validation failed", issues)
        return out


def compile_schema(spec: Any) -> CompiledSchema:
    """Compile a YAML/JSON schema spec into a validator.

    Supported schema formats:
    - {type: "object", fields: [...], allow_extra?: bool}
    - {type: "array", items: <schema>, min_items?, max_items?}
    - {type: "int"|"float"|"bool"|"str"|"any", enum?, min?, max?, min_len?, max_len?, pattern?}
    """
    if not isinstance(spec, dict):
        raise SchemaSpecError("schema spec must be an object")
    typ = spec.get("type", "object")
    if not isinstance(typ, str) or not typ:
        raise SchemaSpecError("schema.type must be a non-empty string")

    t = typ.strip().lower()
    if t in {"int", "float", "bool", "str", "any"}:
        enum = spec.get("enum", [])
        if enum is None:
            enum = []
        if not isinstance(enum, list):
            raise SchemaSpecError("schema.enum must be a list")
        return PrimitiveSchema(
            typ=t,
            enum=tuple(enum),  # type: ignore[arg-type]
            min_len=spec.get("min_len", None),
            max_len=spec.get("max_len", None),
            pattern=spec.get("pattern", None),
            min_value=spec.get("min", None),
            max_value=spec.get("max", None),
        )

    if t == "array":
        items = spec.get("items")
        if items is None:
            raise SchemaSpecError("array schema requires items")
        return ArraySchema(
            items=compile_schema(items),
            min_items=spec.get("min_items", None),
            max_items=spec.get("max_items", None),
        )

    if t == "object":
        allow_extra = bool(spec.get("allow_extra", True))
        raw_fields = spec.get("fields", [])
        if raw_fields is None:
            raw_fields = []
        if not isinstance(raw_fields, list):
            raise SchemaSpecError("object.fields must be a list")
        fields: list[ObjectField] = []
        for i, f in enumerate(raw_fields):
            if not isinstance(f, dict):
                raise SchemaSpecError(f"fields[{i}] must be an object")
            name = f.get("name")
            if not isinstance(name, str) or not name:
                raise SchemaSpecError(f"fields[{i}].name must be non-empty string")
            required = bool(f.get("required", False))
            default = f.get("default", None)
            field_schema = f.get("schema")
            if field_schema is None:
                # shorthand: {name: "x", type: "int", ...}
                field_schema = dict(f)
            fields.append(
                ObjectField(
                    name=name,
                    required=required,
                    default=default,  # type: ignore[assignment]
                    schema=compile_schema(field_schema),
                )
            )
        return ObjectSchema(fields=tuple(fields), allow_extra=allow_extra)

    raise SchemaSpecError(f"unknown schema type: {typ!r}")


def validate_with_schema(schema: CompiledSchema, obj: Any) -> JsonValue:
    return schema.apply(obj, path=())

