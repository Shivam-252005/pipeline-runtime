from __future__ import annotations

from .hec import HecEvent, to_hec_event
from .ecs import to_ecs
from .ocsf import OcsfEvent, normalize_syslog_event
from .suricata_eve import SuricataEveEvent, SuricataEveError, eve_to_ocsf_like, parse_eve_json
from .sinks import JsonlSink, SinkStats, SplunkHecJsonlSink
from .syslog import SyslogEvent, parse_rfc3164

__all__ = [
    "HecEvent",
    "JsonlSink",
    "OcsfEvent",
    "SuricataEveError",
    "SuricataEveEvent",
    "SinkStats",
    "SplunkHecJsonlSink",
    "SyslogEvent",
    "eve_to_ocsf_like",
    "normalize_syslog_event",
    "parse_eve_json",
    "parse_rfc3164",
    "to_ecs",
    "to_hec_event",
]

