from __future__ import annotations

"""Elastic Common Schema (ECS) mapping (offline).

This module converts our OCSF-like normalized events into a subset of ECS.
It intentionally covers only fields used in common security telemetry pipelines.
"""

from dataclasses import dataclass
from typing import Any


def to_ecs(event: dict[str, Any]) -> dict[str, Any]:
    """Map a normalized event to a minimal ECS document."""
    ecs: dict[str, Any] = {}
    # timestamp
    t = event.get("time")
    if isinstance(t, str) and t:
        ecs["@timestamp"] = t

    # event metadata
    ecs_event: dict[str, Any] = {}
    if isinstance(event.get("activity"), str):
        ecs_event["action"] = event["activity"]
    if isinstance(event.get("outcome"), str):
        ecs_event["outcome"] = event["outcome"]
    if isinstance(event.get("severity"), int):
        ecs_event["severity"] = event["severity"]
    if ecs_event:
        ecs["event"] = ecs_event

    # host / service
    dev = event.get("device") or {}
    if isinstance(dev, dict) and isinstance(dev.get("hostname"), str):
        ecs["host"] = {"name": dev["hostname"]}
    svc = event.get("service") or {}
    if isinstance(svc, dict) and isinstance(svc.get("name"), str):
        ecs["service"] = {"name": svc["name"]}

    # user
    actor = event.get("actor") or {}
    if isinstance(actor, dict) and isinstance(actor.get("user"), str):
        ecs["user"] = {"name": actor["user"]}

    # source/destination
    src = event.get("src_endpoint") or {}
    if isinstance(src, dict):
        src_obj: dict[str, Any] = {}
        if isinstance(src.get("ip"), str):
            src_obj["ip"] = src["ip"]
        if isinstance(src.get("port"), int):
            src_obj["port"] = src["port"]
        if src_obj:
            ecs["source"] = src_obj

    dst = event.get("dst_endpoint") or {}
    if isinstance(dst, dict) and isinstance(dst.get("port"), int):
        ecs["destination"] = {"port": dst["port"]}

    # message
    if isinstance(event.get("message"), str):
        ecs["message"] = event["message"]

    # tags / metadata passthrough
    meta = event.get("metadata") or {}
    if isinstance(meta, dict) and meta:
        ecs["labels"] = {str(k): str(v) for k, v in meta.items()}

    return ecs

