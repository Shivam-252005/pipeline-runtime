from __future__ import annotations

"""Catalog of built-in DAG operations.

The DAG engine supports a small set of built-in operations (functions) that can
be wired in a spec file. This module provides structured metadata for tooling.
"""

from dataclasses import dataclass
from typing import Any, Literal


ParamType = Literal["string", "int", "float", "bool", "object", "string_list", "any"]


@dataclass(frozen=True)
class OpParam:
    name: str
    type: ParamType
    required: bool = False
    description: str = ""


@dataclass(frozen=True)
class OpDoc:
    name: str
    summary: str
    params: tuple[OpParam, ...] = ()
    example: str = ""


def _p(name: str, typ: ParamType, *, required: bool = False, description: str = "") -> OpParam:
    return OpParam(name=name, type=typ, required=required, description=description)


def dag_op_catalog() -> list[OpDoc]:
    return [
        OpDoc(name="noop", summary="Return input unchanged."),
        OpDoc(name="const", summary="Return a constant object.", params=(_p("value", "any", required=True),)),
        OpDoc(name="select", summary="Project paths from input.", params=(_p("paths", "string_list", required=True),)),
        OpDoc(name="merge", summary="Merge objects (override wins).", params=(_p("overrides", "object", required=True),)),
        OpDoc(name="drop_keys", summary="Drop top-level keys.", params=(_p("keys", "string_list", required=True),)),
        OpDoc(name="rename_keys", summary="Rename top-level keys.", params=(_p("mapping", "object", required=True),)),
        OpDoc(name="assert", summary="Assert a condition.", params=(_p("expr", "string", required=True),)),
        OpDoc(name="add", summary="Add two numbers.", params=(_p("a", "float", required=True), _p("b", "float", required=True))),
        OpDoc(name="mul", summary="Multiply two numbers.", params=(_p("a", "float", required=True), _p("b", "float", required=True))),
        OpDoc(name="expr", summary="Evaluate an expression in env.", params=(_p("expr", "string", required=True),)),
    ]


def dag_catalog_as_dict() -> dict[str, Any]:
    return {
        "ops": [
            {
                "name": d.name,
                "summary": d.summary,
                "params": [
                    {"name": p.name, "type": p.type, "required": p.required, "description": p.description}
                    for p in d.params
                ],
                "example": d.example,
            }
            for d in dag_op_catalog()
        ]
    }

