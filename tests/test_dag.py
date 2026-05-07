from __future__ import annotations

import pytest

from pipeline_runtime.dag import CycleError, Dag, DagRunner, MissingNodeError, topo_sort


def test_topo_sort_is_deterministic() -> None:
    d = Dag()
    d.add("a", deps=(), fn=lambda p, m: {"a": 1})
    d.add("b", deps=("a",), fn=lambda p, m: {"b": p["a"] + 1})
    d.add("c", deps=("a",), fn=lambda p, m: {"c": p["a"] + 2})
    assert topo_sort(d) == ["a", "b", "c"]


def test_missing_dep_raises() -> None:
    d = Dag()
    d.add("b", deps=("a",), fn=lambda p, m: p)
    with pytest.raises(MissingNodeError):
        d.validate()


def test_cycle_detected() -> None:
    d = Dag()
    d.add("a", deps=("b",), fn=lambda p, m: p)
    d.add("b", deps=("a",), fn=lambda p, m: p)
    with pytest.raises(CycleError):
        topo_sort(d)


def test_runner_merges_dep_outputs() -> None:
    d = Dag()
    d.add("base", deps=(), fn=lambda p, m: {"x": 1})
    d.add("inc", deps=("base",), fn=lambda p, m: {"x": p["x"] + 1})
    st = DagRunner(d).run()
    assert st.outputs["inc"]["x"] == 2


def test_runner_initial_payload_is_visible() -> None:
    d = Dag()
    d.add("n", deps=(), fn=lambda p, m: {"y": p["y"] + 1})
    st = DagRunner(d).run(initial={"y": 1})
    assert st.outputs["n"]["y"] == 2

