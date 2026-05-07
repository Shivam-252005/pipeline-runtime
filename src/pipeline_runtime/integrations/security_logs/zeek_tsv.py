from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, Iterator


class ZeekTsvError(ValueError):
    pass


@dataclass(frozen=True)
class ZeekConnEvent:
    """Minimal representation of a Zeek conn.log row."""

    raw: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)


def _iso_now() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def _parse_float(s: str) -> float | None:
    try:
        return float(s)
    except Exception:
        return None


def _parse_int(s: str) -> int | None:
    try:
        return int(s)
    except Exception:
        return None


def _is_unset(s: str) -> bool:
    return s in {"-", "(empty)", ""}


def parse_zeek_conn_tsv_line(line: str, *, fields: list[str]) -> ZeekConnEvent:
    parts = str(line).rstrip("\n").split("\t")
    if len(parts) != len(fields):
        raise ZeekTsvError(f"field count mismatch: expected {len(fields)}, got {len(parts)}")
    row: dict[str, Any] = {}
    for k, v in zip(fields, parts, strict=True):
        if _is_unset(v):
            row[k] = None
            continue
        # common numeric fields
        if k in {"ts", "duration"}:
            fv = _parse_float(v)
            row[k] = fv if fv is not None else v
        elif k in {"id.orig_p", "id.resp_p", "orig_pkts", "resp_pkts", "orig_bytes", "resp_bytes"}:
            iv = _parse_int(v)
            row[k] = iv if iv is not None else v
        else:
            row[k] = v
    return ZeekConnEvent(raw=row)


def iter_zeek_conn_events(lines: Iterable[str]) -> Iterator[ZeekConnEvent]:
    fields: list[str] | None = None
    for line in lines:
        s = str(line).rstrip("\n")
        if not s.strip():
            continue
        if s.startswith("#fields"):
            fields = s.split("\t")[1:]
            continue
        if s.startswith("#"):
            continue
        if fields is None:
            raise ZeekTsvError("missing #fields header")
        yield parse_zeek_conn_tsv_line(s, fields=fields)


def conn_to_ocsf_like(ev: ZeekConnEvent) -> dict[str, Any]:
    raw = ev.raw
    ts = raw.get("ts")
    time = _iso_now()
    if isinstance(ts, (float, int)):
        time = datetime.fromtimestamp(float(ts), tz=timezone.utc).isoformat()

    src_ip = raw.get("id.orig_h")
    src_port = raw.get("id.orig_p")
    dst_ip = raw.get("id.resp_h")
    dst_port = raw.get("id.resp_p")
    proto = raw.get("proto") or raw.get("service") or "unknown"

    msg = "zeek connection"
    if raw.get("conn_state"):
        msg = f"zeek conn_state={raw.get('conn_state')}"

    meta = {"parser": "zeek:conn", "proto": proto, "uid": raw.get("uid")}
    for k in ("duration", "orig_bytes", "resp_bytes", "orig_pkts", "resp_pkts", "service", "conn_state"):
        if k in raw:
            meta[k] = raw.get(k)

    return {
        "time": time,
        "class_name": "network",
        "severity": 1,
        "activity": "zeek_conn",
        "message": msg,
        "device": {"hostname": "unknown"},
        "service": {"name": "zeek"},
        "actor": None,
        "src_endpoint": (
            {"ip": str(src_ip), "port": int(src_port)} if src_ip and isinstance(src_port, int) else ({"ip": str(src_ip)} if src_ip else None)
        ),
        "dst_endpoint": (
            {"ip": str(dst_ip), "port": int(dst_port)} if dst_ip and isinstance(dst_port, int) else ({"ip": str(dst_ip)} if dst_ip else None)
        ),
        "outcome": None,
        "metadata": meta,
    }

