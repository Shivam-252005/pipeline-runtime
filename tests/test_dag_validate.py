from __future__ import annotations

import pytest

from pipeline_runtime.dag import DagSpec, NodeSpec, SpecValidationError, UnknownOpError, build_dag, validate_spec


def test_validate_duplicate_node_ids() -> None:
    spec = DagSpec(
        version=1,
        nodes=(
            NodeSpec(id="n", deps=(), op="noop", params={}),
            NodeSpec(id="n", deps=(), op="noop", params={}),
        ),
    )
    with pytest.raises(SpecValidationError, match="duplicate"):
        validate_spec(spec)


def test_validate_unknown_dependency() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="a", deps=("missing",), op="noop", params={}),))
    with pytest.raises(SpecValidationError, match="unknown dependency"):
        validate_spec(spec)


def test_validate_self_dependency() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="a", deps=("a",), op="noop", params={}),))
    with pytest.raises(SpecValidationError, match="self"):
        validate_spec(spec)


def test_validate_unknown_op() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="n", deps=(), op="nope", params={}),))
    with pytest.raises(UnknownOpError):
        build_dag(spec)


def test_validate_version() -> None:
    spec = DagSpec(version=0, nodes=(NodeSpec(id="n", deps=(), op="noop", params={}),))
    with pytest.raises(SpecValidationError, match="version"):
        validate_spec(spec)
