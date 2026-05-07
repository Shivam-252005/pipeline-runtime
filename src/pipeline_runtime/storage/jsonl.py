from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator

from ..serialization import dumps_json
from ..serialization import loads_json


@dataclass(frozen=True)
class JsonlWriter:
    path: Path

    def append(self, rows: Iterable[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            for row in rows:
                if not isinstance(row, dict):
                    raise TypeError("jsonl rows must be dicts")
                f.write(dumps_json(row, pretty=False))
                f.write("\n")


@dataclass(frozen=True)
class JsonlReader:
    path: Path

    def iter_rows(self) -> Iterator[dict[str, Any]]:
        if not self.path.exists():
            return
        with self.path.open("r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s:
                    continue
                obj = loads_json(s)
                if not isinstance(obj, dict):
                    raise TypeError("jsonl rows must be objects")
                yield obj

