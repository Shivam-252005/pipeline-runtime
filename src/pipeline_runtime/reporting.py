from __future__ import annotations

from typing import Any

from .models import RunResult
from .serialization import dumps_json


def to_text(report: RunResult) -> str:
    s = report.stats
    lines = [
        f"processors_ran: {s.processors_ran}",
        f"cache_hit: {str(s.cache_hit).lower()}",
        f"duration_ms: {s.duration_ms}",
    ]
    if report.warnings:
        lines.append("warnings:")
        for w in report.warnings:
            lines.append(f"  - {w}")
    return "\n".join(lines) + "\n"


def to_json(report: RunResult, *, pretty: bool = False) -> str:
    obj: dict[str, Any] = {
        "payload_in": report.payload_in,
        "payload_out": report.payload_out,
        "stats": {
            "processors_ran": report.stats.processors_ran,
            "cache_hit": report.stats.cache_hit,
            "duration_ms": report.stats.duration_ms,
        },
        "warnings": list(report.warnings),
    }
    return dumps_json(obj, pretty=pretty) + "\n"

