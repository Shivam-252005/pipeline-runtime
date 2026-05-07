from __future__ import annotations

from dataclasses import dataclass
from importlib import metadata
from typing import Any, Callable, Iterable

from .errors import Issue, ValidationError
from .processors.base import Processor


@dataclass(frozen=True)
class PluginSpec:
    name: str
    factory: Callable[[], Processor]


def _load_entrypoint(ep: metadata.EntryPoint) -> PluginSpec:
    try:
        obj = ep.load()
    except Exception as e:
        raise ValidationError("failed to load plugin", [Issue((ep.name,), str(e), "plugin_load_error")])

    if not callable(obj):
        raise ValidationError("plugin must be callable", [Issue((ep.name,), "plugin must be callable", "type_error")])

    # Plugin entrypoint returns a Processor factory (no-arg callable)
    def _factory() -> Processor:
        proc = obj()  # type: ignore[misc]
        if not callable(proc):
            raise ValidationError("plugin factory must return a processor", [Issue((ep.name,), "invalid processor", "type_error")])
        return proc  # type: ignore[return-value]

    return PluginSpec(name=ep.name, factory=_factory)


def discover_plugins(group: str = "pipeline_runtime.processors") -> list[PluginSpec]:
    eps = metadata.entry_points()
    group_eps: Iterable[metadata.EntryPoint]
    if hasattr(eps, "select"):
        group_eps = eps.select(group=group)  # type: ignore[attr-defined]
    else:
        group_eps = eps.get(group, [])  # type: ignore[assignment]

    out: list[PluginSpec] = []
    for ep in sorted(group_eps, key=lambda e: e.name):
        out.append(_load_entrypoint(ep))
    return out


def load_plugin_names(group: str = "pipeline_runtime.processors") -> list[str]:
    return [p.name for p in discover_plugins(group=group)]

