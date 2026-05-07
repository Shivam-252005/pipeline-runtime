from __future__ import annotations

import socket
import time
import urllib.request

from pipeline_runtime.metrics import Metrics
from pipeline_runtime.server import MetricsHTTPServer, ServerConfig


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    _, port = s.getsockname()
    s.close()
    return int(port)


def test_metrics_http_server_health_and_metrics() -> None:
    port = _free_port()
    m = Metrics()
    m.inc("pipeline_runs_total", by=2)
    srv = MetricsHTTPServer(cfg=ServerConfig(host="127.0.0.1", port=port), metrics=m)
    srv.start_in_background()
    try:
        # give the background thread a moment to bind the socket
        deadline = time.time() + 2.0
        last_err: Exception | None = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=0.5) as r:
                    body = r.read().decode("utf-8")
                    assert '"ok": true' in body
                last_err = None
                break
            except Exception as e:
                last_err = e
                time.sleep(0.02)
        if last_err is not None:
            raise last_err
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/metrics") as r:
            text = r.read().decode("utf-8")
            assert "pipeline_runs_total 2" in text
    finally:
        srv.shutdown()

