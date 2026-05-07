from __future__ import annotations

import re

from .metrics import Metrics


_NAME_RE = re.compile(r"[^a-zA-Z0-9_:]")


def _sanitize_name(name: str) -> str:
    # Prometheus metric name constraints are stricter; keep this simple.
    n = _NAME_RE.sub("_", name.strip())
    if not n:
        return "metric"
    if n[0].isdigit():
        n = "_" + n
    return n


def to_prometheus_text(metrics: Metrics) -> str:
    """Export counters in Prometheus text exposition format (no labels)."""
    lines: list[str] = []
    for c in metrics.snapshot():
        name = _sanitize_name(c.name)
        lines.append(f"# TYPE {name} counter")
        lines.append(f"{name} {int(c.value)}")
    return "\n".join(lines) + ("\n" if lines else "")

