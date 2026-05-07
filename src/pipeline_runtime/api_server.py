from __future__ import annotations

"""Local HTTP API server.

This server exposes a small HTTP API around the library to make it easy to:
- run pipelines over HTTP in local demos
- validate payloads against schema DSL
- inspect config schema and processor catalog

Security:
- This server is intended for localhost development only.
- Do not expose it publicly without putting it behind authentication and TLS.
"""

import json
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Callable

from .api_models import RunRequest, ValidateRequest
from .catalog import catalog_as_json_schema
from .config_schema import app_config_json_schema
from .config_sources import ConfigSource, from_text, overrides_from_kv
from .errors import ValidationError
from .payload_validation import load_payload_schema_from_yaml_text, validate_payload_obj
from .pipeline import Pipeline
from .pipeline_spec import build_registry_from_spec, load_pipeline_spec_from_sources
from .registry import Registry
from .serialization import dumps_json, dumps_yaml, loads_json


class ApiError(RuntimeError):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = int(status)
        self.message = str(message)


@dataclass(frozen=True)
class ApiServerConfig:
    host: str = "127.0.0.1"
    port: int = 8080


def _json_response(handler: BaseHTTPRequestHandler, status: int, obj: Any) -> None:
    body = dumps_json(obj, pretty=False).encode("utf-8")
    handler.send_response(int(status))
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _read_json(handler: BaseHTTPRequestHandler) -> Any:
    n = int(handler.headers.get("Content-Length", "0") or "0")
    raw = handler.rfile.read(n) if n > 0 else b""
    if not raw:
        return {}
    try:
        return loads_json(raw.decode("utf-8"))
    except Exception as e:
        raise ApiError(400, f"invalid json body: {e}") from e


class _Router:
    def __init__(self) -> None:
        self._routes: dict[tuple[str, str], Callable[[BaseHTTPRequestHandler], None]] = {}

    def add(self, method: str, path: str, fn: Callable[[BaseHTTPRequestHandler], None]) -> None:
        self._routes[(method.upper(), path)] = fn

    def dispatch(self, method: str, path: str) -> Callable[[BaseHTTPRequestHandler], None] | None:
        return self._routes.get((method.upper(), path))


def build_router() -> _Router:
    r = _Router()

    def healthz(h: BaseHTTPRequestHandler) -> None:
        _json_response(h, 200, {"ok": True})

    def config_schema(h: BaseHTTPRequestHandler) -> None:
        _json_response(h, 200, app_config_json_schema())

    def processor_catalog(h: BaseHTTPRequestHandler) -> None:
        _json_response(h, 200, catalog_as_json_schema())

    def run(h: BaseHTTPRequestHandler) -> None:
        obj = _read_json(h)
        req = RunRequest.from_json(obj)
        overrides = overrides_from_kv(req.overrides)
        # use pipeline spec loader (supports processors list)
        sources: list[ConfigSource] = [from_text("request", req.config_yaml)]
        if overrides:
            sources.append(from_text("overrides", dumps_yaml(overrides)))
        spec = load_pipeline_spec_from_sources(sources)
        pipeline = Pipeline(spec.cfg, build_registry_from_spec(spec))
        out = pipeline.run(req.payload)
        _json_response(h, 200, {"output": out})

    def validate(h: BaseHTTPRequestHandler) -> None:
        obj = _read_json(h)
        req = ValidateRequest.from_json(obj)
        schema = load_payload_schema_from_yaml_text(req.schema_yaml)
        out = validate_payload_obj(schema, req.payload)
        _json_response(h, 200, {"ok": True, "normalized": out})

    r.add("GET", "/healthz", healthz)
    r.add("GET", "/config/schema", config_schema)
    r.add("GET", "/processors/catalog", processor_catalog)
    r.add("POST", "/run", run)
    r.add("POST", "/validate", validate)
    return r


class ApiRequestHandler(BaseHTTPRequestHandler):
    router = build_router()

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        # keep server quiet by default; callers can wrap HTTPServer if needed
        return

    def do_GET(self) -> None:  # noqa: N802
        self._handle()

    def do_POST(self) -> None:  # noqa: N802
        self._handle()

    def _handle(self) -> None:
        try:
            fn = self.router.dispatch(self.command, self.path)
            if fn is None:
                raise ApiError(404, "not found")
            fn(self)
        except ApiError as e:
            _json_response(self, e.status, {"error": e.message})
        except ValidationError as e:
            _json_response(self, 400, {"error": str(e), "issues": [i.to_dict() for i in e.issues]})
        except Exception as e:
            _json_response(self, 500, {"error": str(e)})


class ApiServer:
    def __init__(self, cfg: ApiServerConfig | None = None) -> None:
        self.cfg = cfg or ApiServerConfig()
        self._httpd = HTTPServer((self.cfg.host, int(self.cfg.port)), ApiRequestHandler)
        self.bound_host, self.bound_port = self._httpd.server_address[0], int(self._httpd.server_address[1])

    def serve_forever(self) -> None:
        self._httpd.serve_forever()

    def shutdown(self) -> None:
        self._httpd.shutdown()

    def start_in_background(self) -> threading.Thread:
        # ensure socket is bound before returning
        t = threading.Thread(target=self.serve_forever, daemon=True)
        t.start()
        return t

