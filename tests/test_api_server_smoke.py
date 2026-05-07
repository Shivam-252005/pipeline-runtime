from __future__ import annotations

import json
import urllib.request
from pathlib import Path

from pipeline_runtime.api_server import ApiServer, ApiServerConfig


def test_api_healthz_smoke() -> None:
    srv = ApiServer(ApiServerConfig(host="127.0.0.1", port=0))
    t = srv.start_in_background()
    try:
        with urllib.request.urlopen(f"http://{srv.bound_host}:{srv.bound_port}/healthz", timeout=2) as resp:
            body = resp.read().decode("utf-8")
        obj = json.loads(body)
        assert obj["ok"] is True
    finally:
        srv.shutdown()
        t.join(timeout=2)

