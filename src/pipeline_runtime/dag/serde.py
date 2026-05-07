from __future__ import annotations

from typing import Any

from ..serialization import dumps_json, loads_json, loads_yaml
from .spec import DagSpec, NodeSpec


def spec_from_obj(obj: Any) -> DagSpec:
    if not isinstance(obj, dict):
        raise TypeError("dag spec must be an object")
    version = int(obj.get("version", 1))
    raw_nodes = obj.get("nodes", [])
    if not isinstance(raw_nodes, list):
        raise TypeError("nodes must be a list")

    nodes: list[NodeSpec] = []
    for n in raw_nodes:
        if not isinstance(n, dict):
            raise TypeError("node must be an object")
        nid = n.get("id")
        op = n.get("op")
        deps = n.get("deps", [])
        params = n.get("params", {})
        if not isinstance(nid, str) or not nid:
            raise TypeError("node.id must be a non-empty string")
        if not isinstance(op, str) or not op:
            raise TypeError("node.op must be a non-empty string")
        if not isinstance(deps, list) or not all(isinstance(x, str) for x in deps):
            raise TypeError("node.deps must be a list[str]")
        if not isinstance(params, dict):
            raise TypeError("node.params must be an object")
        nodes.append(NodeSpec(id=nid, deps=tuple(deps), op=op, params=dict(params)))

    return DagSpec(version=version, nodes=tuple(nodes))


def spec_to_obj(spec: DagSpec) -> dict[str, Any]:
    return {
        "version": spec.version,
        "nodes": [
            {"id": n.id, "deps": list(n.deps), "op": n.op, "params": dict(n.params)}
            for n in spec.nodes
        ],
    }


def load_spec_json(text: str) -> DagSpec:
    return spec_from_obj(loads_json(text))


def load_spec_yaml(text: str) -> DagSpec:
    return spec_from_obj(loads_yaml(text))


def dump_spec_json(spec: DagSpec, *, pretty: bool = False) -> str:
    return dumps_json(spec_to_obj(spec), pretty=pretty) + "\n"

