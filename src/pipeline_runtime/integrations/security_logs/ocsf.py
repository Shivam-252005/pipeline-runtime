from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Literal

from .syslog import SyslogEvent


EventClass = Literal["authentication", "authorization", "process", "network", "unknown"]


@dataclass(frozen=True)
class OcsfEvent:
    """A small OCSF-inspired normalized event.

    This is intentionally *not* a full OCSF implementation; it captures the
    minimum structure needed for a realistic security log pipeline:
    - stable fields
    - reasoned classification
    - explicit parsing of common auth events
    """

    time: str
    class_name: EventClass
    severity: int
    activity: str
    message: str
    device_hostname: str
    service: str
    actor_user: str | None = None
    src_ip: str | None = None
    src_port: int | None = None
    dst_port: int | None = None
    outcome: str | None = None
    metadata: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "time": self.time,
            "class_name": self.class_name,
            "severity": self.severity,
            "activity": self.activity,
            "message": self.message,
            "device": {"hostname": self.device_hostname},
            "service": {"name": self.service},
            "actor": ({"user": self.actor_user} if self.actor_user else None),
            "src_endpoint": ({"ip": self.src_ip, "port": self.src_port} if self.src_ip else None),
            "dst_endpoint": ({"port": self.dst_port} if self.dst_port else None),
            "outcome": self.outcome,
            "metadata": self.metadata or {},
        }


_SSH_FAIL = re.compile(
    r"Failed password for (invalid user )?(?P<user>[A-Za-z0-9._-]+) from (?P<ip>[0-9a-fA-F:.]+) port (?P<port>\d+)"
)
_SSH_ACCEPT = re.compile(
    r"Accepted (password|publickey) for (?P<user>[A-Za-z0-9._-]+) from (?P<ip>[0-9a-fA-F:.]+) port (?P<port>\d+)"
)
_SUDO = re.compile(r"(?P<user>[A-Za-z0-9._-]+)\s*:\s*TTY=.*;\s*PWD=.*;\s*USER=(?P<as_user>[A-Za-z0-9._-]+)\s*;\s*COMMAND=(?P<cmd>.*)$")


def _iso(ts: datetime | None) -> str:
    if ts is None:
        return datetime.now(tz=timezone.utc).isoformat()
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc).isoformat()


def _is_ip(text: str) -> bool:
    try:
        ipaddress.ip_address(text)
        return True
    except Exception:
        return False


def normalize_syslog_event(ev: SyslogEvent) -> OcsfEvent:
    """Normalize a SyslogEvent into a stable OCSF-like shape."""
    msg = ev.message
    service = ev.app

    m = _SSH_FAIL.search(msg)
    if m and _is_ip(m.group("ip")):
        return OcsfEvent(
            time=_iso(ev.timestamp),
            class_name="authentication",
            severity=7,
            activity="ssh_login_failed",
            message=msg,
            device_hostname=ev.host,
            service=service,
            actor_user=m.group("user"),
            src_ip=m.group("ip"),
            src_port=int(m.group("port")),
            dst_port=22,
            outcome="failure",
            metadata={"parser": "rfc3164:ssh"},
        )

    m2 = _SSH_ACCEPT.search(msg)
    if m2 and _is_ip(m2.group("ip")):
        return OcsfEvent(
            time=_iso(ev.timestamp),
            class_name="authentication",
            severity=3,
            activity="ssh_login_succeeded",
            message=msg,
            device_hostname=ev.host,
            service=service,
            actor_user=m2.group("user"),
            src_ip=m2.group("ip"),
            src_port=int(m2.group("port")),
            dst_port=22,
            outcome="success",
            metadata={"parser": "rfc3164:ssh"},
        )

    m3 = _SUDO.search(msg)
    if m3:
        return OcsfEvent(
            time=_iso(ev.timestamp),
            class_name="authorization",
            severity=4,
            activity="sudo_command",
            message=msg,
            device_hostname=ev.host,
            service=service,
            actor_user=m3.group("user"),
            outcome="success",
            metadata={"as_user": m3.group("as_user"), "command": m3.group("cmd"), "parser": "rfc3164:sudo"},
        )

    return OcsfEvent(
        time=_iso(ev.timestamp),
        class_name="unknown",
        severity=1,
        activity="raw_syslog",
        message=msg,
        device_hostname=ev.host,
        service=service,
        metadata={"parser": "rfc3164"},
    )

