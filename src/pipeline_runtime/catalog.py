from __future__ import annotations

"""Processor catalog for documentation and tooling.

The toolkit supports multiple ways to build a pipeline:
- programmatic `Registry.register`
- config-driven pipeline specs (`pipeline_spec.py`)
- CLI flag-based built-ins (a small subset)

To enable richer tooling (docs generators, `--help` that lists processors, IDE
completion, validation of pipeline specs), this module provides a structured
catalog of known processors and their expected parameters.

This is *not* a runtime dependency for processor execution; it is a metadata
layer intended for introspection and documentation.
"""

from dataclasses import dataclass
from typing import Any, Literal


ParamType = Literal[
    "string",
    "int",
    "float",
    "bool",
    "string_list",
    "object",
    "string_map",
    "any",
]


@dataclass(frozen=True)
class ProcessorParam:
    name: str
    type: ParamType
    required: bool = False
    description: str = ""


@dataclass(frozen=True)
class ProcessorDoc:
    """Documentation for a processor factory."""

    name: str
    summary: str
    params: tuple[ProcessorParam, ...] = ()
    example: str = ""


def _p(name: str, typ: ParamType, *, required: bool = False, description: str = "") -> ProcessorParam:
    return ProcessorParam(name=name, type=typ, required=required, description=description)


def builtin_processor_catalog() -> list[ProcessorDoc]:
    """Return a deterministic catalog of built-in processors.

    The catalog is maintained manually and serves as a stable contract for
    docs and config validation.
    """
    return [
        ProcessorDoc(
            name="require_keys",
            summary="Require one or more top-level keys to exist.",
            params=(
                _p("keys", "string_list", required=True, description="List of required keys."),
                _p("strict", "bool", required=False, description="Override strict mode for this processor."),
            ),
            example="name: require_keys\nargs:\n  keys: [user_id, event_type]\n",
        ),
        ProcessorDoc(
            name="keep_keys",
            summary="Keep only a set of top-level keys (drop the rest).",
            params=(
                _p("keys", "string_list", required=True, description="Keys to keep."),
            ),
            example="name: keep_keys\nargs:\n  keys: [user, event]\n",
        ),
        ProcessorDoc(
            name="drop_keys",
            summary="Drop a set of top-level keys.",
            params=(
                _p("keys", "string_list", required=True, description="Keys to drop."),
            ),
            example="name: drop_keys\nargs:\n  keys: [debug, raw]\n",
        ),
        ProcessorDoc(
            name="schema_validate",
            summary="Validate payload using object schema constraints.",
            params=(
                _p("schema", "object", required=True, description="Schema object."),
                _p("strict", "bool", required=False, description="Override strict mode."),
            ),
        ),
        ProcessorDoc(
            name="schema_validate_dsl",
            summary="Validate payload using the schema DSL.",
            params=(
                _p("schema", "object", required=True, description="Schema DSL mapping."),
                _p("strict", "bool", required=False, description="Override strict mode."),
            ),
        ),
        ProcessorDoc(
            name="select_paths",
            summary="Project dotted paths into a new payload.",
            params=(
                _p("paths", "string_list", required=True, description="Paths to keep."),
                _p("strict", "bool", required=False, description="Override strict mode."),
            ),
        ),
        ProcessorDoc(
            name="drop_paths",
            summary="Drop dotted paths.",
            params=(
                _p("paths", "string_list", required=True, description="Paths to drop."),
            ),
        ),
        ProcessorDoc(
            name="rename_paths",
            summary="Rename dotted paths (move values).",
            params=(
                _p("mapping", "string_map", required=True, description="Mapping of src_path -> dst_path."),
            ),
        ),
        ProcessorDoc(
            name="normalize_payload_keys",
            summary="Normalize keys (strip + lower) on the top-level payload keys.",
            params=(
                _p("lower", "bool", required=False, description="Lower-case keys."),
                _p("strip", "bool", required=False, description="Strip whitespace from keys."),
            ),
        ),
        ProcessorDoc(
            name="cast_fields",
            summary="Cast field values to specific types (int/float/bool/str).",
            params=(
                _p("mapping", "string_map", required=True, description="Mapping path -> type."),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="redact_paths",
            summary="Redact values at paths using a fixed replacement token.",
            params=(
                _p("paths", "string_list", required=True),
                _p("replacement", "string", required=False),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="enrich_expressions",
            summary="Compute and set fields from expressions evaluated against payload.",
            params=(
                _p("mapping", "string_map", required=True, description="Mapping path -> expression."),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="default_paths",
            summary="Set defaults for missing dotted paths.",
            params=(
                _p("defaults", "object", required=True, description="Mapping of path -> value."),
            ),
        ),
        ProcessorDoc(
            name="require_paths",
            summary="Require dotted paths (nested) to exist.",
            params=(
                _p("paths", "string_list", required=True),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="delete_if_present",
            summary="Delete dotted paths if present.",
            params=(
                _p("paths", "string_list", required=True),
            ),
        ),
        ProcessorDoc(
            name="regex_replace",
            summary="Regex replace on a string field.",
            params=(
                _p("path", "string", required=True),
                _p("pattern", "string", required=True),
                _p("repl", "string", required=True),
                _p("flags", "int", required=False),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="split_field",
            summary="Split a string field into a list of strings.",
            params=(
                _p("path", "string", required=True),
                _p("sep", "string", required=False),
                _p("out", "string", required=False),
                _p("strip", "bool", required=False),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="join_field",
            summary="Join a list[str] field into a single string.",
            params=(
                _p("path", "string", required=True),
                _p("sep", "string", required=False),
                _p("out", "string", required=False),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="stable_hash_fields",
            summary="Compute a stable digest over selected fields.",
            params=(
                _p("paths", "string_list", required=True),
                _p("out", "string", required=False),
                _p("algorithm", "string", required=False),
                _p("strict", "bool", required=False),
            ),
        ),
        ProcessorDoc(
            name="add_uuid",
            summary="Add a uuid4 hex string at a path.",
            params=(
                _p("path", "string", required=False),
            ),
        ),
        ProcessorDoc(
            name="add_timestamp_ms",
            summary="Add current unix timestamp in milliseconds at a path.",
            params=(
                _p("path", "string", required=False),
            ),
        ),
        ProcessorDoc(
            name="apply_expression",
            summary="Evaluate an expression and write the result to a path.",
            params=(
                _p("path", "string", required=True),
                _p("expr", "string", required=True),
                _p("strict", "bool", required=False),
            ),
        ),
    ]


def catalog_as_json_schema() -> dict[str, Any]:
    """Return a JSON-schema-like representation of the catalog itself."""
    items: list[dict[str, Any]] = []
    for d in builtin_processor_catalog():
        items.append(
            {
                "name": d.name,
                "summary": d.summary,
                "params": [
                    {
                        "name": p.name,
                        "type": p.type,
                        "required": p.required,
                        "description": p.description,
                    }
                    for p in d.params
                ],
                "example": d.example,
            }
        )
    return {"processors": items}

