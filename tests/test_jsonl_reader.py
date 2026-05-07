from __future__ import annotations

from pathlib import Path

from pipeline_runtime.storage.jsonl import JsonlReader, JsonlWriter


def test_jsonl_reader_roundtrip(tmp_path: Path) -> None:
    p = tmp_path / "rows.jsonl"
    JsonlWriter(p).append([{"a": 1}, {"b": 2}])
    rows = list(JsonlReader(p).iter_rows())
    assert rows == [{"a": 1}, {"b": 2}]


def test_jsonl_reader_missing_file_is_empty(tmp_path: Path) -> None:
    p = tmp_path / "missing.jsonl"
    assert list(JsonlReader(p).iter_rows()) == []

