from __future__ import annotations

"""Core building blocks.

Keep imports here intentionally lightweight to avoid circular imports between
core components and higher-level orchestration (e.g. `Registry`, `Pipeline`).
"""

from .types import JsonObject, JsonValue
from .schema import Field, ObjectSchema, SchemaError
from .rules import Rule, RuleSet
from .executor import ExecutionPlan, Executor, ExecutionError
from .hooks import Hook, HookEvent, HookManager

__all__ = [
    "ExecutionError",
    "ExecutionPlan",
    "Executor",
    "Field",
    "Hook",
    "HookEvent",
    "HookManager",
    "JsonObject",
    "JsonValue",
    "ObjectSchema",
    "Rule",
    "RuleSet",
    "SchemaError",
]

