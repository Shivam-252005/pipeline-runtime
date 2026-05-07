from __future__ import annotations

import json
from pathlib import Path

from pipeline_runtime.integrations.security_logs import SplunkHecJsonlSink, to_hec_event


def test_to_hec_event_wraps_normalized() -> None:
    norm = {"time": "2026-05-07T00:00:00+00:00", "class_name": "authentication", "message": "x"}
    hec = to_hec_event(norm, host="h1", index="sec")
    obj = hec.to_dict()
    assert obj["host"] == "h1"
    assert obj["index"] == "sec"
    assert obj["event"]["class_name"] == "authentication"


def test_hec_jsonl_sink_writes_jsonl(tmp_path: Path) -> None:
    out = tmp_path / "out.jsonl"
    sink = SplunkHecJsonlSink(out, host="h1", index="sec")
    stats = sink.write([{"time": "2026-05-07T00:00:00+00:00", "message": "x"}])
    assert stats.wrote == 1
    line = out.read_text(encoding="utf-8").strip().splitlines()[0]
    obj = json.loads(line)
    assert obj["host"] == "h1"
    assert obj["event"]["message"] == "x"

