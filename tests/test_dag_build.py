from __future__ import annotations

import pytest

from pipeline_runtime.dag import DagError, DagRunner, DagSpec, NodeSpec, build_dag


def test_build_and_run_simple_ops() -> None:
    spec = DagSpec(
        version=1,
        nodes=(
            NodeSpec(id="n1", deps=(), op="const", params={"name": "a", "value": 2}),
            NodeSpec(id="n2", deps=("n1",), op="merge", params={"extra": {"b": 3}}),
            NodeSpec(id="n3", deps=("n2",), op="add", params={"a": "a", "b": "b", "out": "c"}),
        ),
    )
    dag = build_dag(spec)
    st = DagRunner(dag).run()
    assert st.outputs["n3"]["c"] == 5


def test_build_includes_initial_payload() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="n", deps=(), op="mul", params={"a": "x", "b": "y", "out": "z"}),))
    st = DagRunner(build_dag(spec)).run(initial={"x": 2, "y": 4})
    assert st.outputs["n"]["z"] == 8


def test_expr_op_evaluates_over_payload() -> None:
    spec = DagSpec(
        version=1,
        nodes=(
            NodeSpec(id="n1", deps=(), op="merge", params={"extra": {"x": 2, "y": 3}}),
            NodeSpec(id="n2", deps=("n1",), op="expr", params={"source": "x * y", "out": "z"}),
        ),
    )
    st = DagRunner(build_dag(spec)).run()
    assert st.outputs["n2"]["z"] == 6


def test_expr_op_invalid_source_is_type_error() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="n", deps=(), op="expr", params={"source": ""}),))
    with pytest.raises(TypeError, match="expr.source"):
        DagRunner(build_dag(spec)).run()


def test_expr_op_bad_syntax_raises_dag_error() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="n", deps=(), op="expr", params={"source": "1 +"}),))
    with pytest.raises(DagError, match="expr failed"):
        DagRunner(build_dag(spec)).run()


def test_drop_keys_and_rename_keys_ops() -> None:
    spec = DagSpec(
        version=1,
        nodes=(
            NodeSpec(id="n1", deps=(), op="merge", params={"extra": {"a": 1, "b": 2, "c": 3}}),
            NodeSpec(id="n2", deps=("n1",), op="drop_keys", params={"keys": ["b"]}),
            NodeSpec(id="n3", deps=("n2",), op="rename_keys", params={"mapping": {"c": "d"}}),
        ),
    )
    st = DagRunner(build_dag(spec)).run()
    assert st.outputs["n3"] == {"a": 1, "d": 3}


def test_assert_op_raises_with_message() -> None:
    spec = DagSpec(version=1, nodes=(NodeSpec(id="n", deps=(), op="assert", params={"cond": False, "message": "nope"}),))
    with pytest.raises(DagError, match="nope"):
        DagRunner(build_dag(spec)).run()

