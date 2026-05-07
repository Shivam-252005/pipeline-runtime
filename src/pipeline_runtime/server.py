from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Callable

from .metrics import Metrics
from .metrics_prometheus import to_prometheus_text


@dataclass(frozen=True)
class ServerConfig:
    host: str = "127.0.0.1"
    port: int = 8000


class MetricsHTTPServer:
    """A tiny HTTP server that exposes health + metrics.

    Endpoints:
    - GET /healthz  -> {"ok": true}
    - GET /metrics  -> Prometheus text format
    """

    def __init__(self, *, cfg: ServerConfig, metrics: Metrics) -> None:
        self.cfg = cfg
        self.metrics = metrics
        self._httpd: HTTPServer | None = None
        self._thread: threading.Thread | None = None

    def _make_handler(self) -> type[BaseHTTPRequestHandler]:
        metrics = self.metrics

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args) -> None:  # noqa: A003
                # keep server quiet by default (callers can wrap if needed)
                return

            def do_GET(self) -> None:  # noqa: N802
                if self.path in {"/healthz", "/health"}:
                    body = json.dumps({"ok": True}, sort_keys=True).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                if self.path == "/metrics":
                    text = to_prometheus_text(metrics).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
                    self.send_header("Content-Length", str(len(text)))
                    self.end_headers()
                    self.wfile.write(text)
                    return

                self.send_response(404)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(b"not found\n")

        return Handler

    def serve_forever(self) -> None:
        httpd = self._httpd
        if httpd is None:
            handler = self._make_handler()
            httpd = HTTPServer((self.cfg.host, int(self.cfg.port)), handler)
            self._httpd = httpd
        try:
            httpd.serve_forever()
        finally:
            httpd.server_close()

    def start_in_background(self) -> None:
        if self._thread is not None:
            raise RuntimeError("server already started")
        # Bind the socket in the foreground so callers can safely connect right after.
        if self._httpd is None:
            handler = self._make_handler()
            self._httpd = HTTPServer((self.cfg.host, int(self.cfg.port)), handler)

        t = threading.Thread(target=self.serve_forever, name="metrics-http-server", daemon=True)
        self._thread = t
        t.start()

    def shutdown(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()

