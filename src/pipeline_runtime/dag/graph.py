from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from .errors import CycleError, MissingNodeError


NodeFn = Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class Node:
    id: str
    deps: tuple[str, ...]
    fn: NodeFn


class Dag:
    def __init__(self) -> None:
        self._nodes: dict[str, Node] = {}

    def add(self, node_id: str, *, deps: tuple[str, ...] = (), fn: NodeFn) -> None:
        self._nodes[node_id] = Node(id=node_id, deps=tuple(deps), fn=fn)

    def get(self, node_id: str) -> Node:
        try:
            return self._nodes[node_id]
        except KeyError:
            raise MissingNodeError(node_id)

    def nodes(self) -> list[Node]:
        return list(self._nodes.values())

    def ids(self) -> list[str]:
        return sorted(self._nodes.keys())

    def validate(self) -> None:
        # existence of deps
        for n in self._nodes.values():
            for d in n.deps:
                if d not in self._nodes:
                    raise MissingNodeError(d)
        # cycles
        topo_sort(self)


def topo_sort(dag: Dag) -> list[str]:
    """
    Kahn topo sort.
    Raises CycleError on cycles.
    """
    nodes = {n.id: n for n in dag.nodes()}
    indeg: dict[str, int] = {k: 0 for k in nodes}
    children: dict[str, list[str]] = {k: [] for k in nodes}

    for n in nodes.values():
        for d in n.deps:
            indeg[n.id] += 1
            children[d].append(n.id)

    q = [k for k, v in indeg.items() if v == 0]
    q.sort()
    out: list[str] = []

    while q:
        cur = q.pop(0)
        out.append(cur)
        for ch in sorted(children[cur]):
            indeg[ch] -= 1
            if indeg[ch] == 0:
                q.append(ch)
                q.sort()

    if len(out) != len(nodes):
        # Build a small cycle witness: pick any node still with indegree > 0 and walk deps.
        stuck = [k for k, v in indeg.items() if v > 0]
        start = sorted(stuck)[0] if stuck else "<unknown>"
        seen: set[str] = set()
        cur = start
        trail: list[str] = []
        while cur not in seen and cur in nodes:
            seen.add(cur)
            trail.append(cur)
            nxt = nodes[cur].deps[0] if nodes[cur].deps else cur
            cur = nxt
        if cur in trail:
            i = trail.index(cur)
            cycle = trail[i:] + [cur]
        else:
            cycle = trail[:2] + [trail[0]] if trail else [start, start]
        raise CycleError(cycle)

    return out

