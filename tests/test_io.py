from __future__ import annotations

from pathlib import Path

import pytest

from pipeline_runtime.errors import ValidationError
from pipeline_runtime.io import iter_jsonlines, read_json, write_json, write_jsonlines


def test_read_json_rejects_non_object(tmp_path: Path) -> None:
    p = tmp_path / "x.json"
    p.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(ValidationError):
        read_json(p)


def test_write_json_roundtrip(tmp_path: Path) -> None:
    p = tmp_path / "x.json"
    write_json(p, {"b": 1, "a": 2})
    assert read_json(p) == {"a": 2, "b": 1}


def test_iter_jsonlines_skips_blanks() -> None:
    rows = list(iter_jsonlines('\n\n{"a":1}\n\n'))
    assert len(rows) == 1
    assert rows[0].line_no == 3
    assert rows[0].obj == {"a": 1}


def test_iter_jsonlines_rejects_scalar() -> None:
    with pytest.raises(ValidationError):
        list(iter_jsonlines("1\\n"))


def test_write_jsonlines_writes_compact(tmp_path: Path) -> None:
    p = tmp_path / "x.jsonl"
    write_jsonlines(p, [{"b": 1, "a": 2}])
    assert p.read_text(encoding="utf-8") == '{"a":2,"b":1}\n'

