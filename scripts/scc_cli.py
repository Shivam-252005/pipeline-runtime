from __future__ import annotations

import argparse
import json
from pathlib import Path

from pipeline_runtime import Pipeline, Registry, load_config, parse_json


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog='scc')
    p.add_argument('--config', type=Path, required=True)
    p.add_argument('--payload', type=str, required=True)
    args = p.parse_args(argv)

    cfg = load_config(yaml_text=args.config.read_text(encoding='utf-8'))
    reg = Registry()
    # default registry is empty; pipeline becomes a validation + caching harness
    out = Pipeline(cfg, reg).run(parse_json(args.payload))
    print(json.dumps(out, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
