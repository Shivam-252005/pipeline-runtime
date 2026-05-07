from __future__ import annotations

from .errors import SpecValidationError, UnknownOpError
from .ops import OpRegistry
from .spec import DagSpec


def validate_spec(spec: DagSpec, *, ops: OpRegistry | None = None) -> None:
    """
    Validate DAG spec structure before building a graph.
    Does not check for cycles; graph validation handles that.
    """
    if spec.version < 1:
        raise SpecValidationError("dag spec version must be >= 1")

    ids: list[str] = [n.id for n in spec.nodes]
    if len(ids) != len(set(ids)):
        raise SpecValidationError("duplicate node id")

    known = set(ids)
    for n in spec.nodes:
        for d in n.deps:
            if d == n.id:
                raise SpecValidationError(f"node {n.id!r}: dependency on self")
            if d not in known:
                raise SpecValidationError(f"node {n.id!r}: unknown dependency {d!r}")
        if ops is not None and not ops.has(n.op):
            raise UnknownOpError(n.op)
