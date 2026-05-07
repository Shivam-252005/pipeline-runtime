from __future__ import annotations

from typing import Any

from .graph import Dag
from .ops import OpRegistry, default_ops
from .spec import DagSpec, NodeSpec
from .validate import validate_spec


def build_dag(spec: DagSpec, *, ops: OpRegistry | None = None) -> Dag:
    """
    Convert a DagSpec into an executable Dag.
    Nodes are turned into NodeFn using the operation registry.
    """
    opreg = ops or default_ops()
    validate_spec(spec, ops=opreg)

    dag = Dag()

    for n in spec.nodes:
        fn = _node_fn(n, opreg)
        dag.add(n.id, deps=n.deps, fn=fn)

    dag.validate()
    return dag


def _node_fn(spec: NodeSpec, ops: OpRegistry):
    op = ops.get(spec.op)

    def _fn(payload: dict[str, Any], meta: dict[str, Any]) -> dict[str, Any]:
        return op(payload, meta, spec)

    return _fn

