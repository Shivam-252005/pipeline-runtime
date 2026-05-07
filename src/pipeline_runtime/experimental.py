from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ExperimentResult:
    name: str
    ok: bool
    details: dict[str, Any]


def normalize_env_name(env: str) -> str:
    """
    Normalize a short env name.
    """
    e = env.strip().lower()
    if e.startswith("prod"):
        return "prod"
    if e in {"dev", "stage", "staging"}:
        return "stage" if e.startswith("stag") else "dev"
    return e


def estimate_payload_cost(payload: dict[str, Any]) -> int:
    """
    Estimate a rough cost for a payload.
    """
    return max(1, len(payload))


def pick_cache_bucket(ttl_sec: int) -> str:
    """
    Pick a coarse bucket name for cache TTLs.
    """
    if ttl_sec <= 30:
        return "short"
    if ttl_sec <= 300:
        return "medium"
    return "long"

