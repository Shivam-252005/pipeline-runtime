from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Protocol

from ..errors import Issue, ValidationError
from ..models import RunResult, RunStats
from ..processors.base import ProcessorContext
from .hooks import HookEvent, HookManager
from .rules import RuleSet
from .schema import ObjectSchema
from .types import JsonObject


class ExecutionError(RuntimeError):
    pass


@dataclass(frozen=True)
class ExecutionPlan:
    schema: ObjectSchema | None = None
    rules: RuleSet | None = None


class _RegisteredLike(Protocol):
    def call(self, payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]: ...


class RegistryLike(Protocol):
    def chain(self) -> list[_RegisteredLike]: ...


class Executor:
    """
    Higher-level execution that combines:
    - optional schema validation
    - optional rules (pre-processing)
    - registry processors (main processing)
    - hooks (before/after/error)
    """

    def __init__(self, *, registry: RegistryLike, ctx: ProcessorContext, plan: ExecutionPlan | None = None) -> None:
        self.registry = registry
        self.ctx = ctx
        self.plan = plan or ExecutionPlan()
        self.hooks = HookManager()

    def run(self, payload: JsonObject) -> RunResult:
        start = int(time.time() * 1000)
        warnings: list[str] = []

        self.hooks.emit(HookEvent.BEFORE_RUN, payload, {"env": self.ctx.env})

        try:
            cur: JsonObject = dict(payload)
            if self.plan.rules is not None:
                cur = self.plan.rules.apply(cur)
            if self.plan.schema is not None:
                cur = self.plan.schema.apply(cur)

            out: dict[str, Any] = dict(cur)
            for reg in self.registry.chain():
                out = reg.call(out, self.ctx)

            end = int(time.time() * 1000)
            rr = RunResult(
                payload_in=dict(payload),
                payload_out=dict(out),
                stats=RunStats(
                    processors_ran=len(self.registry.chain()),
                    cache_hit=False,
                    duration_ms=max(0, end - start),
                ),
                warnings=warnings,
            )
            self.hooks.emit(HookEvent.AFTER_RUN, rr.payload_out, {"duration_ms": rr.stats.duration_ms})
            return rr
        except ValidationError as e:
            self.hooks.emit(HookEvent.ON_ERROR, payload, {"kind": "validation", "issues": len(e.issues)})
            raise
        except Exception as e:
            self.hooks.emit(HookEvent.ON_ERROR, payload, {"kind": "exception", "error": str(e)})
            raise ExecutionError(str(e)) from e

