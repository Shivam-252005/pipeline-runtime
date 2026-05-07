from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, Iterator


class SuricataEveError(ValueError):
    pass


@dataclass(frozen=True)
class SuricataEveEvent:
    """Minimal representation of a Suricata EVE JSON event."""

    raw: dict[str, Any]

    @property
    def event_type(self) -> str:
        v = self.raw.get("event_type")
        return str(v) if v is not None else ""

    @property
    def timestamp(self) -> str:
        # Suricata emits ISO8601-like strings with timezone. Keep original if present.
        v = self.raw.get("timestamp")
        return str(v) if v is not None else ""

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)


def _iso_now() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def parse_eve_json(line: str) -> SuricataEveEvent:
    s = str(line).strip()
    if not s:
        raise SuricataEveError("empty line")
    try:
        obj = json.loads(s)
    except Exception as e:
        raise SuricataEveError(f"invalid JSON: {e}") from e
    if not isinstance(obj, dict):
        raise SuricataEveError("EVE line must be a JSON object")
    return SuricataEveEvent(raw=obj)


def iter_eve_events(lines: Iterable[str]) -> Iterator[SuricataEveEvent]:
    for line in lines:
        s = str(line).strip()
        if not s:
            continue
        yield parse_eve_json(s)


def eve_to_ocsf_like(ev: SuricataEveEvent) -> dict[str, Any]:
    """Map Suricata EVE event into the runtime's OCSF-like shape (best-effort).

    This is intentionally minimal and focuses on common alert/dns/flow fields.
    """

    raw = ev.raw
    et = ev.event_type
    ts = raw.get("timestamp") or _iso_now()

    # Common network fields (exist across several event types)
    src_ip = raw.get("src_ip") or raw.get("src", {}).get("ip")
    src_port = raw.get("src_port") or raw.get("src", {}).get("port")
    dest_ip = raw.get("dest_ip") or raw.get("dest", {}).get("ip")
    dest_port = raw.get("dest_port") or raw.get("dest", {}).get("port")

    activity = f"suricata_{et}" if et else "suricata_event"
    severity = 2
    class_name = "network"
    outcome = None
    message = ""
    meta: dict[str, Any] = {"parser": "suricata:eve", "event_type": et}

    if et == "alert":
        alert = raw.get("alert") if isinstance(raw.get("alert"), dict) else {}
        message = str(alert.get("signature") or alert.get("category") or "suricata alert")
        sev = alert.get("severity")
        if isinstance(sev, int):
            severity = max(1, min(10, 11 - int(sev)))  # invert: 1(high) -> 10, 3 -> 8
        meta["alert"] = alert
        outcome = "unknown"
    elif et == "dns":
        dns = raw.get("dns") if isinstance(raw.get("dns"), dict) else {}
        rrname = dns.get("rrname")
        rtype = dns.get("rrtype")
        message = f"dns {rtype} {rrname}".strip()
        meta["dns"] = dns
    elif et == "flow":
        flow = raw.get("flow") if isinstance(raw.get("flow"), dict) else {}
        message = "network flow"
        meta["flow"] = flow

    # Keep device hostname if present; Suricata sometimes emits host via "host" in metadata.
    host = raw.get("host") or raw.get("metadata", {}).get("host") or raw.get("sensor_id") or "unknown"

    out: dict[str, Any] = {
        "time": str(ts),
        "class_name": class_name,
        "severity": int(severity),
        "activity": activity,
        "message": message,
        "device": {"hostname": str(host)},
        "service": {"name": "suricata"},
        "actor": None,
        "src_endpoint": ({"ip": str(src_ip), "port": int(src_port)} if src_ip and src_port is not None else ({"ip": str(src_ip)} if src_ip else None)),
        "dst_endpoint": (
            {"ip": str(dest_ip), "port": int(dest_port)} if dest_ip and dest_port is not None else ({"ip": str(dest_ip)} if dest_ip else None)
        ),
        "outcome": outcome,
        "metadata": meta,
    }
    return out

