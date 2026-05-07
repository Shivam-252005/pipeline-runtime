from __future__ import annotations

import pytest

from pipeline_runtime.dag import DagSpec, NodeSpec, dump_spec_json, load_spec_json, load_spec_yaml, spec_to_obj


def test_json_roundtrip() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="a", deps=(), op="noop", params={}),))
    s = dump_spec_json(spec, pretty=False)
    back = load_spec_json(s)
    assert back == spec


def test_yaml_load() -> None:
    y = """\
version: 1
nodes:
  - id: a
    deps: []
    op: noop
    params: {}
"""
    spec = load_spec_yaml(y)
    assert spec.nodes[0].id == "a"


def test_invalid_node_raises() -> None:
    with pytest.raises(TypeError):
        load_spec_json('{\"version\":1,\"nodes\":[{\"id\":1,\"op\":\"x\"}]}')

