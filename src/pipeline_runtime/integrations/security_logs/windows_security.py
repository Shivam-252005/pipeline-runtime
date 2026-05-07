from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, Iterator


class WindowsSecurityEventError(ValueError):
    pass


@dataclass(frozen=True)
class WindowsSecurityEvent:
    """Minimal representation of a Windows Security Event JSON record."""

    raw: dict[str, Any]

    @property
    def event_id(self) -> int | None:
        v = self.raw.get("EventID") or self.raw.get("event_id") or self.raw.get("eventId")
        try:
            return int(v)
        except Exception:
            return None

    @property
    def time_created(self) -> str:
        # Common shapes in the wild:
        # - {"TimeCreated": "2026-05-07T10:00:00.123Z"}
        # - {"TimeCreated": {"SystemTime": "..."}}
        tc = self.raw.get("TimeCreated")
        if isinstance(tc, str):
            return tc
        if isinstance(tc, dict) and isinstance(tc.get("SystemTime"), str):
            return str(tc["SystemTime"])
        return ""

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)


def _iso_now() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def parse_windows_security_event_json(line: str) -> WindowsSecurityEvent:
    s = str(line).strip()
    if not s:
        raise WindowsSecurityEventError("empty line")
    try:
        obj = json.loads(s)
    except Exception as e:
        raise WindowsSecurityEventError(f"invalid JSON: {e}") from e
    if not isinstance(obj, dict):
        raise WindowsSecurityEventError("event line must be a JSON object")
    return WindowsSecurityEvent(raw=obj)


def iter_windows_security_events(lines: Iterable[str]) -> Iterator[WindowsSecurityEvent]:
    for line in lines:
        s = str(line).strip()
        if not s:
            continue
        yield parse_windows_security_event_json(s)


def _get(raw: dict[str, Any], *keys: str) -> Any:
    for k in keys:
        if k in raw:
            return raw.get(k)
    return None


def _get_data_field(raw: dict[str, Any], name: str) -> Any:
    # Support a few common collectors:
    # - {"EventData": {"TargetUserName": "..."}}
    # - {"EventData": {"Data": [{"@Name":"TargetUserName","#text":"..."}]}}
    # - {"event_data": {...}}
    ed = _get(raw, "EventData", "event_data")
    if isinstance(ed, dict):
        if name in ed:
            return ed.get(name)
        data = ed.get("Data")
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and (item.get("@Name") == name or item.get("Name") == name):
                    return item.get("#text") or item.get("value") or item.get("Value")
    return None


def windows_to_ocsf_like(ev: WindowsSecurityEvent) -> dict[str, Any]:
    """Map Windows Security event JSON into the runtime's OCSF-like shape (best-effort).

    Focuses on:
    - 4624: successful logon
    - 4625: failed logon
    """

    raw = ev.raw
    eid = ev.event_id
    time = ev.time_created or str(_get(raw, "timestamp", "@timestamp")) or _iso_now()
    host = str(_get(raw, "Computer", "computer", "host", "hostname") or "unknown")

    activity = "windows_security_event"
    class_name = "authentication"
    severity = 3
    outcome: str | None = None
    msg = str(_get(raw, "Message", "message") or "")

    actor_user = _get_data_field(raw, "TargetUserName") or _get_data_field(raw, "SubjectUserName")
    ip = _get_data_field(raw, "IpAddress") or _get_data_field(raw, "WorkstationName")
    port = _get_data_field(raw, "IpPort")

    meta: dict[str, Any] = {"parser": "windows:security", "event_id": eid}

    if eid == 4624:
        activity = "windows_logon_succeeded"
        severity = 2
        outcome = "success"
    elif eid == 4625:
        activity = "windows_logon_failed"
        severity = 7
        outcome = "failure"
        # Common reason fields
        meta["failure_reason"] = _get_data_field(raw, "FailureReason")
        meta["status"] = _get_data_field(raw, "Status")
        meta["sub_status"] = _get_data_field(raw, "SubStatus")

    src_endpoint: dict[str, Any] | None = None
    if isinstance(ip, str) and ip and ip not in {"-", "::1", "127.0.0.1"}:
        src_endpoint = {"ip": ip}
        try:
            if port is not None:
                src_endpoint["port"] = int(port)
        except Exception:
            pass

    return {
        "time": str(time),
        "class_name": class_name,
        "severity": int(severity),
        "activity": activity,
        "message": msg or activity,
        "device": {"hostname": host},
        "service": {"name": "windows-security"},
        "actor": ({"user": str(actor_user)} if actor_user else None),
        "src_endpoint": src_endpoint,
        "dst_endpoint": None,
        "outcome": outcome,
        "metadata": meta,
    }

