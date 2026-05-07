from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class NodeSpec:
    id: str
    deps: tuple[str, ...]
    op: str
    params: dict[str, Any]


@dataclass(frozen=True)
class DagSpec:
    version: int
    nodes: tuple[NodeSpec, ...]

