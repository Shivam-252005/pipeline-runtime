"""Stable smoke tests that should pass at every task base commit."""

from __future__ import annotations

from pipeline_runtime import Registry


def test_registry_ordering_smoke() -> None:
    r = Registry()
    r.register("b", lambda x: x, priority=20)
    r.register("a", lambda x: x, priority=10)
    assert [x.name for x in r.chain()] == ["a", "b"]
