from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .graph import Dag, topo_sort


@dataclass(frozen=True)
class RunState:
    order: list[str]
    outputs: dict[str, dict[str, Any]]


class DagRunner:
    def __init__(self, dag: Dag) -> None:
        self.dag = dag

    def run(self, *, initial: dict[str, Any] | None = None, meta: dict[str, Any] | None = None) -> RunState:
        init = dict(initial or {})
        m = dict(meta or {})
        order = topo_sort(self.dag)
        outputs: dict[str, dict[str, Any]] = {}

        for node_id in order:
            node = self.dag.get(node_id)
            # Merge dependency outputs (later deps override earlier if key conflicts)
            cur: dict[str, Any] = dict(init)
            for dep in node.deps:
                cur.update(outputs[dep])
            out = node.fn(cur, m)
            outputs[node_id] = dict(out)

        return RunState(order=order, outputs=outputs)

