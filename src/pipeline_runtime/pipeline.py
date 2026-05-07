from __future__ import annotations

import json
import time
from typing import Any

from .cache import global_cache
from .config import AppConfig
from .errors import Issue, ValidationError
from .registry import Registry
from .utils import stable_hash
from .models import RunResult, RunStats
from .processors.base import ProcessorContext


def parse_json(text: str) -> dict[str, Any]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValidationError("invalid json", [Issue((), str(e), "json_decode_error")])
    if not isinstance(data, dict):
        raise ValidationError("payload must be an object", [Issue((), "payload must be an object", "type_error")])
    return data


class Pipeline:
    def __init__(self, cfg: AppConfig, registry: Registry) -> None:
        self.cfg = cfg
        self.registry = registry
        self.cache = global_cache(cfg.cache_ttl_sec)

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        # cache key includes environment + strict flag + payload
        key = stable_hash({"env": self.cfg.env, "strict": self.cfg.strict, "payload": payload})
        ctx = ProcessorContext(env=self.cfg.env, strict=self.cfg.strict)

        def _compute() -> dict[str, Any]:
            out = dict(payload)
            for reg in self.registry.chain():
                out = reg.call(out, ctx)
            return out

        return self.cache.get_or_set(key, _compute)

    def run_with_report(self, payload: dict[str, Any]) -> RunResult:
        start = int(time.time() * 1000)
        key = stable_hash({"env": self.cfg.env, "strict": self.cfg.strict, "payload": payload})
        cache_hit = False

        ctx = ProcessorContext(env=self.cfg.env, strict=self.cfg.strict)

        def _compute() -> dict[str, Any]:
            nonlocal cache_hit
            cache_hit = False
            out = dict(payload)
            for reg in self.registry.chain():
                out = reg.call(out, ctx)
            return out

        # detect cache hit by checking if key is already present (best-effort)
        if key in getattr(self.cache, "_data", {}):
            cache_hit = True

        out = self.cache.get_or_set(key, _compute)
        end = int(time.time() * 1000)
        stats = RunStats(processors_ran=len(self.registry.chain()), cache_hit=cache_hit, duration_ms=max(0, end - start))
        return RunResult(payload_in=dict(payload), payload_out=dict(out), stats=stats)

