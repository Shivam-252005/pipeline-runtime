from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


class SyslogParseError(ValueError):
    pass


_MONTHS = {
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
}


@dataclass(frozen=True)
class SyslogEvent:
    """A minimal RFC3164-like syslog event representation."""

    raw: str
    timestamp: datetime | None
    host: str
    app: str
    pid: int | None
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "raw": self.raw,
            "timestamp": (self.timestamp.replace(tzinfo=timezone.utc).isoformat() if self.timestamp else None),
            "host": self.host,
            "app": self.app,
            "pid": self.pid,
            "message": self.message,
        }


# Example:
#   May  7 01:23:45 host sshd[1234]: Failed password for invalid user admin from 1.2.3.4 port 22 ssh2
_RFC3164 = re.compile(
    r"^(?P<mon>[A-Z][a-z]{2})\s+(?P<day>\d{1,2})\s+(?P<h>\d{2}):(?P<m>\d{2}):(?P<s>\d{2})\s+"
    r"(?P<host>[^\s]+)\s+(?P<tag>[A-Za-z0-9_.-]+)(?:\[(?P<pid>\d+)\])?:\s*(?P<msg>.*)$"
)


def _infer_year(mon: int, *, now: datetime) -> int:
    # RFC3164 timestamps do not include year. In practice, syslog streams cross
    # year boundaries; the common convention is to infer year based on "now".
    # If we are in January and the event month is December, treat it as last year.
    # If we are in December and the event month is January, treat it as next year.
    now_utc = now.astimezone(timezone.utc) if now.tzinfo else now.replace(tzinfo=timezone.utc)
    if now_utc.month == 1 and mon == 12:
        return now_utc.year - 1
    if now_utc.month == 12 and mon == 1:
        return now_utc.year + 1
    return now_utc.year


def _parse_timestamp(mon: str, day: str, h: str, m: str, s: str, *, year: int | None = None, now: datetime | None = None) -> datetime:
    mo = _MONTHS.get(mon)
    if mo is None:
        raise SyslogParseError(f"unknown month: {mon!r}")
    if year is None:
        y = _infer_year(int(mo), now=(now or datetime.now(tz=timezone.utc)))
    else:
        y = int(year)
    return datetime(y, int(mo), int(day), int(h), int(m), int(s), tzinfo=timezone.utc)


def parse_rfc3164(line: str, *, year: int | None = None, now: datetime | None = None) -> SyslogEvent:
    """Parse a common RFC3164 syslog line.

    This intentionally supports only a conservative subset that covers most
    Linux auth/syslog formats.
    """
    raw = str(line).rstrip("\n")
    m = _RFC3164.match(raw)
    if not m:
        raise SyslogParseError("unsupported syslog format")
    ts = _parse_timestamp(m.group("mon"), m.group("day"), m.group("h"), m.group("m"), m.group("s"), year=year, now=now)
    pid = int(m.group("pid")) if m.group("pid") else None
    return SyslogEvent(
        raw=raw,
        timestamp=ts,
        host=m.group("host"),
        app=m.group("tag"),
        pid=pid,
        message=m.group("msg"),
    )

