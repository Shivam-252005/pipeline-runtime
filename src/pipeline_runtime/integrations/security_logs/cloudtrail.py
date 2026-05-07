from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, Iterator


class CloudTrailError(ValueError):
    pass


@dataclass(frozen=True)
class CloudTrailEvent:
    """Minimal representation of an AWS CloudTrail event record."""

    raw: dict[str, Any]

    @property
    def event_name(self) -> str:
        v = self.raw.get("eventName")
        return str(v) if v is not None else ""

    @property
    def event_source(self) -> str:
        v = self.raw.get("eventSource")
        return str(v) if v is not None else ""

    @property
    def event_time(self) -> str:
        v = self.raw.get("eventTime") or self.raw.get("@timestamp") or self.raw.get("time")
        return str(v) if v is not None else ""

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)


def _iso_now() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def parse_cloudtrail_json(line: str) -> CloudTrailEvent:
    s = str(line).strip()
    if not s:
        raise CloudTrailError("empty line")
    try:
        obj = json.loads(s)
    except Exception as e:
        raise CloudTrailError(f"invalid JSON: {e}") from e
    if not isinstance(obj, dict):
        raise CloudTrailError("CloudTrail line must be a JSON object")
    return CloudTrailEvent(raw=obj)


def iter_cloudtrail_events(lines: Iterable[str]) -> Iterator[CloudTrailEvent]:
    for line in lines:
        s = str(line).strip()
        if not s:
            continue
        yield parse_cloudtrail_json(s)


def _get(raw: dict[str, Any], *keys: str) -> Any:
    for k in keys:
        if k in raw:
            return raw.get(k)
    return None


def cloudtrail_to_ocsf_like(ev: CloudTrailEvent) -> dict[str, Any]:
    """Map CloudTrail into the runtime's OCSF-like shape (best-effort).

    Focuses on common auth-related events:
    - ConsoleLogin
    - AssumeRole
    """

    raw = ev.raw
    time = ev.event_time or _iso_now()

    # actor identity
    ui = raw.get("userIdentity") if isinstance(raw.get("userIdentity"), dict) else {}
    actor_user = ui.get("userName") or ui.get("principalId") or ui.get("arn")
    src_ip = raw.get("sourceIPAddress")
    ua = raw.get("userAgent")

    event_name = ev.event_name
    src = ev.event_source

    class_name = "authentication"
    severity = 3
    outcome: str | None = None
    activity = "cloudtrail_event"
    msg = f"{src}:{event_name}".strip(":")

    meta: dict[str, Any] = {
        "parser": "aws:cloudtrail",
        "event_source": src,
        "event_name": event_name,
        "aws_region": raw.get("awsRegion"),
        "event_id": raw.get("eventID"),
    }
    if ua:
        meta["user_agent"] = ua

    if event_name == "ConsoleLogin":
        activity = "aws_console_login"
        rr = raw.get("responseElements") if isinstance(raw.get("responseElements"), dict) else {}
        res = rr.get("ConsoleLogin")
        if isinstance(res, str):
            if res.lower() == "success":
                outcome = "success"
                severity = 2
            elif res.lower() == "failure":
                outcome = "failure"
                severity = 7
        meta["login_result"] = res
    elif event_name == "AssumeRole":
        activity = "aws_assume_role"
        class_name = "authorization"
        outcome = "success" if raw.get("errorCode") is None else "failure"
        severity = 4 if outcome == "success" else 8
        req = raw.get("requestParameters") if isinstance(raw.get("requestParameters"), dict) else {}
        meta["role_arn"] = req.get("roleArn")
        meta["role_session_name"] = req.get("roleSessionName")

    src_endpoint: dict[str, Any] | None = None
    if isinstance(src_ip, str) and src_ip:
        src_endpoint = {"ip": src_ip}

    return {
        "time": str(time),
        "class_name": class_name,
        "severity": int(severity),
        "activity": activity,
        "message": msg,
        "device": {"hostname": "aws"},
        "service": {"name": "cloudtrail"},
        "actor": ({"user": str(actor_user)} if actor_user else None),
        "src_endpoint": src_endpoint,
        "dst_endpoint": None,
        "outcome": outcome,
        "metadata": meta,
    }

