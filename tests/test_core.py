from __future__ import annotations

import pytest

from pipeline_runtime.core import (
    ExecutionPlan,
    Executor,
    HookEvent,
    ObjectSchema,
    RuleSet,
    SchemaError,
)
from pipeline_runtime.core.rules import coerce_int, drop_if_null, require_field
from pipeline_runtime.core.schema import int_field, str_field
from pipeline_runtime.errors import ValidationError
from pipeline_runtime.processors.base import ProcessorContext
from pipeline_runtime.registry import Registry


def test_schema_applies_defaults_and_validates() -> None:
    s = ObjectSchema(fields=(int_field("a", required=True), str_field("b", default="x")), allow_extra=True)
    out = s.apply({"a": 1})
    assert out["b"] == "x"
    with pytest.raises(ValidationError):
        s.apply({"b": "x"})


def test_rules_coerce_and_drop() -> None:
    rs = RuleSet(rules=(coerce_int("a"), drop_if_null("b")))
    out = rs.apply({"a": "2", "b": None})
    assert out == {"a": 2}


def test_executor_runs_plan_and_registry() -> None:
    reg = Registry()
    reg.register("add", lambda d: {**d, "z": 1}, priority=0)
    plan = ExecutionPlan(
        schema=ObjectSchema(fields=(int_field("a", required=True),), allow_extra=True),
        rules=RuleSet(rules=(coerce_int("a"),)),
    )
    ex = Executor(registry=reg, ctx=ProcessorContext(env="dev", strict=True), plan=plan)
    rr = ex.run({"a": "1"})
    assert rr.payload_out["a"] == 1 and rr.payload_out["z"] == 1


def test_executor_hooks_fire() -> None:
    reg = Registry()
    ex = Executor(registry=reg, ctx=ProcessorContext(env="dev", strict=True))
    events: list[HookEvent] = []
    ex.hooks.add(lambda ev, payload, meta: events.append(ev))
    ex.run({"a": 1})
    assert events[0] == HookEvent.BEFORE_RUN
    assert events[-1] == HookEvent.AFTER_RUN


def test_schema_type_errors_surface() -> None:
    s = ObjectSchema(fields=(int_field("a", required=True),), allow_extra=True)
    with pytest.raises(ValidationError):
        s.apply({"a": "nope"})

