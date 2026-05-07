from __future__ import annotations

"""Splunk HEC-compatible event formatting (offline).

This module does *not* send HTTP requests. It only produces payloads that can
be forwarded by an external shipper (Fluent Bit, Vector, Splunk UF) or by a
separate process.
"""

from dataclasses import dataclass
from typing import Any

from ...serialization import dumps_json


@dataclass(frozen=True)
class HecEvent:
    """A minimal Splunk HEC event envelope."""

    time: float
    host: str
    source: str
    sourcetype: str
    index: str | None
    event: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "time": float(self.time),
            "host": self.host,
            "source": self.source,
            "sourcetype": self.sourcetype,
            "event": self.event,
        }
        if self.index:
            out["index"] = self.index
        return out

    def to_json(self) -> str:
        return dumps_json(self.to_dict(), pretty=False)


def to_hec_event(
    normalized: dict[str, Any],
    *,
    host: str,
    source: str = "pipeline-runtime",
    sourcetype: str = "pipeline_runtime:security",
    index: str | None = None,
    time_field: str = "time",
) -> HecEvent:
    """Wrap a normalized event in a HEC envelope.

    `normalized` should be a dict, typically from `OcsfEvent.to_dict()`.
    """
    t_raw = normalized.get(time_field)
    # HEC expects epoch seconds; accept ISO-8601 and fall back to 0.
    t = 0.0
    if isinstance(t_raw, (int, float)):
        t = float(t_raw)
    elif isinstance(t_raw, str) and t_raw:
        # ISO-8601 parse is intentionally shallow; use a shipper for perfect parsing.
        # We keep deterministic behavior by not depending on dateutil.
        import datetime as _dt

        try:
            dt = _dt.datetime.fromisoformat(t_raw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=_dt.timezone.utc)
            t = dt.timestamp()
        except Exception:
            t = 0.0
    return HecEvent(time=t, host=str(host), source=str(source), sourcetype=str(sourcetype), index=index, event=dict(normalized))

