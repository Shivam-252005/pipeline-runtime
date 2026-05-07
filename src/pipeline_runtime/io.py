from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator

from .errors import Issue, ValidationError


@dataclass(frozen=True)
class JsonLine:
    """A single JSONL line payload with its original line number."""

    line_no: int
    obj: dict[str, Any]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as e:
        raise ValidationError("invalid json file", [Issue((), str(e), "json_decode_error", {"path": str(path)})])
    if not isinstance(data, dict):
        raise ValidationError(
            "json root must be an object",
            [Issue((), "json root must be an object", "type_error", {"path": str(path)})],
        )
    return data


def iter_jsonlines(text: str) -> Iterator[JsonLine]:
    for i, raw in enumerate(text.splitlines(), start=1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ValidationError("invalid jsonl", [Issue((), str(e), "json_decode_error", {"line_no": i})])
        if not isinstance(obj, dict):
            raise ValidationError("jsonl entry must be an object", [Issue((), "entry must be an object", "type_error")])
        yield JsonLine(line_no=i, obj=obj)


def write_json(path: Path, obj: dict[str, Any]) -> None:
    path.write_text(json.dumps(obj, sort_keys=True, indent=2), encoding="utf-8")


def write_jsonlines(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    buf = []
    for row in rows:
        if not isinstance(row, dict):
            raise TypeError("jsonlines rows must be dicts")
        buf.append(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
    path.write_text("\n".join(buf) + ("\n" if buf else ""), encoding="utf-8")

