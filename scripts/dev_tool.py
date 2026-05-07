from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _maybe_truncate_keys(keys: list[str], *, limit: int) -> list[str]:
    return keys[: max(1, limit)]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="dev-tool")
    p.add_argument("--in", dest="inp", type=Path, required=True)
    args = p.parse_args(argv)

    data = load_json(args.inp)
    print("keys:", sorted(list(data.keys())))  # type: ignore[union-attr]
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

