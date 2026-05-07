from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from .config import AppConfig, load_config
from .config_sources import ConfigSource, merge_sources, overrides_from_kv, sources_from_path
from .core.schema_dsl import SchemaSpecError, compile_schema
from .processors import builtins as pb
from .registry import Registry
from .serialization import dumps_yaml, loads_yaml


class SpecError(ValueError):
    pass


@dataclass(frozen=True)
class ProcessorSpec:
    op: str
    name: str
    priority: int
    params: dict[str, Any]


@dataclass(frozen=True)
class PipelineSpec:
    cfg: AppConfig
    processors: tuple[ProcessorSpec, ...]


def _load_object(yaml_text: str, *, name: str) -> dict[str, Any]:
    raw = loads_yaml(yaml_text)
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise SpecError(f"{name} must be a mapping")
    return dict(raw)


def _parse_schema(obj: Any):
    try:
        return compile_schema(obj)
    except SchemaSpecError as e:
        raise SpecError(str(e)) from e


def _parse_processor_specs(obj: dict[str, Any]) -> list[ProcessorSpec]:
    raw = obj.get("processors", [])
    if raw is None:
        raw = []
    if not isinstance(raw, list):
        raise SpecError("processors must be a list")

    out: list[ProcessorSpec] = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            raise SpecError(f"processors[{i}] must be an object")
        op = item.get("op")
        if not isinstance(op, str) or not op:
            raise SpecError(f"processors[{i}].op must be a non-empty string")
        name = item.get("name", op)
        if not isinstance(name, str) or not name:
            raise SpecError(f"processors[{i}].name must be a non-empty string")
        priority = int(item.get("priority", 100))
        params = item.get("params", {})
        if params is None:
            params = {}
        if not isinstance(params, dict):
            raise SpecError(f"processors[{i}].params must be an object")
        out.append(ProcessorSpec(op=op, name=name, priority=priority, params=dict(params)))
    return out


def load_pipeline_spec_from_sources(sources: list[ConfigSource]) -> PipelineSpec:
    merged = merge_sources(sources)

    # Extract app config by dumping back to YAML and reusing the existing loader.
    # This preserves env override behavior in `load_config`.
    cfg = load_config(yaml_text=dumps_yaml(merged))

    procs = _parse_processor_specs(merged)
    return PipelineSpec(cfg=cfg, processors=tuple(procs))


def load_pipeline_spec(path: Path, *, overrides: Iterable[str] | None = None) -> PipelineSpec:
    sources = sources_from_path(path)
    if overrides:
        ov = overrides_from_kv(list(overrides))
        sources = [*sources, ConfigSource(name="<overrides>", yaml_text=dumps_yaml(ov))]
    return load_pipeline_spec_from_sources(sources)


def build_registry_from_spec(spec: PipelineSpec) -> Registry:
    r = Registry()
    for ps in spec.processors:
        op = ps.op
        p = ps.params
        if op == "require_keys":
            r.register(ps.name, pb.require_keys(p.get("keys", [])), priority=ps.priority)
        elif op == "add_field":
            r.register(ps.name, pb.add_field(str(p["name"]), p.get("value")), priority=ps.priority)
        elif op == "drop_field":
            r.register(ps.name, pb.drop_field(str(p["name"])), priority=ps.priority)
        elif op == "rename_field":
            r.register(ps.name, pb.rename_field(str(p["old"]), str(p["new"])), priority=ps.priority)
        elif op == "drop_paths":
            r.register(ps.name, pb.drop_paths(p.get("paths", [])), priority=ps.priority)
        elif op == "rename_paths":
            r.register(ps.name, pb.rename_paths(p.get("mapping", {})), priority=ps.priority)
        elif op == "select_paths":
            r.register(ps.name, pb.select_paths(p.get("paths", []), strict=p.get("strict", None)), priority=ps.priority)
        elif op == "normalize_keys":
            r.register(ps.name, pb.normalize_payload_keys(lower=bool(p.get("lower", True)), strip=bool(p.get("strip", True))), priority=ps.priority)
        elif op == "cast_fields":
            r.register(ps.name, pb.cast_fields(p.get("mapping", {}), strict=p.get("strict", None)), priority=ps.priority)
        elif op == "redact_paths":
            r.register(ps.name, pb.redact_paths(p.get("paths", []), replacement=p.get("replacement", "***")), priority=ps.priority)
        elif op == "enrich":
            r.register(ps.name, pb.enrich_expressions(p.get("mapping", {}), strict=p.get("strict", None)), priority=ps.priority)
        elif op == "schema_validate":
            schema_obj = p.get("schema")
            schema = _parse_schema(schema_obj)
            # schema_validate currently expects core.ObjectSchema; for DSL schemas use a wrapper
            r.register(ps.name, pb.schema_validate_dsl(schema), priority=ps.priority)
        else:
            raise SpecError(f"unknown processor op: {op!r}")
    return r

