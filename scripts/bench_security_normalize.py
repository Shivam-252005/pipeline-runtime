from __future__ import annotations

import argparse
import time
from pathlib import Path

import sys

# Allow running from a repo checkout without installation.
REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from pipeline_runtime.integrations.security_logs import normalize_syslog_event, parse_rfc3164  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--iters", type=int, default=1)
    args = ap.parse_args()

    lines = [x for x in args.input.read_text(encoding="utf-8").splitlines() if x.strip()]
    if not lines:
        raise SystemExit("empty input")

    iters = max(1, int(args.iters))
    n = 0
    t0 = time.perf_counter()
    for _ in range(iters):
        for line in lines:
            ev = parse_rfc3164(line)
            _ = normalize_syslog_event(ev).to_dict()
            n += 1
    t1 = time.perf_counter()
    sec = t1 - t0
    eps = n / sec if sec > 0 else 0.0
    print({"events": n, "seconds": sec, "events_per_second": eps})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

