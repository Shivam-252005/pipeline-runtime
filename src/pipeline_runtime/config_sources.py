from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import AppConfig, load_config
from .serialization import dumps_yaml, loads_yaml
from .utils import deep_merge


@dataclass(frozen=True)
class ConfigSource:
    """Represents a source of configuration (file/text/env)."""

    name: str
    yaml_text: str


def from_file(path: Path) -> ConfigSource:
    return ConfigSource(name=str(path), yaml_text=path.read_text(encoding="utf-8"))


def from_text(name: str, yaml_text: str) -> ConfigSource:
    return ConfigSource(name=name, yaml_text=yaml_text)


def merge_sources(sources: list[ConfigSource]) -> dict[str, Any]:
    """Deep-merge YAML mappings from multiple sources (later sources win).

    This intentionally uses a *deep* merge so nested keys can be overridden
    without having to repeat the entire nested structure in later layers.
    """
    merged: dict[str, Any] = {}
    for src in sources:
        raw = loads_yaml(src.yaml_text)
        if raw is None:
            raw = {}
        if not isinstance(raw, dict):
            raise ValueError(f"config source {src.name} must be a mapping")
        merged = deep_merge(merged, raw)
    return merged


def load_from_sources(sources: list[ConfigSource]) -> AppConfig:
    # Merge YAML mappings and reuse existing validation in `load_config`.
    merged = merge_sources(sources)
    # Dump back to YAML text for load_config (keeps env override behavior consistent).
    yaml_text = dumps_yaml(merged)
    return load_config(yaml_text=yaml_text)


def _coerce_scalar(text: str) -> Any:
    """Best-effort parsing for CLI overrides.

    - `true/false/on/off/yes/no/1/0` -> bool
    - integers -> int
    - floats -> float
    - JSON objects/arrays/strings/numbers -> via YAML loader (safe)
    - otherwise -> raw string
    """
    s = text.strip()
    if not s:
        return ""
    low = s.lower()
    if low in {"true", "yes", "y", "on", "1"}:
        return True
    if low in {"false", "no", "n", "off", "0"}:
        return False
    try:
        if "." not in s:
            return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    # YAML safe-load can parse quoted strings, arrays, objects, null, etc.
    try:
        v = loads_yaml(s)
        if v is not None:
            return v
    except Exception:
        pass
    return s


def overrides_from_kv(items: list[str]) -> dict[str, Any]:
    """Parse `key=value` overrides where key is dotted path (e.g. `cache.ttl_sec=5`)."""
    out: dict[str, Any] = {}
    for raw in items:
        if "=" not in raw:
            raise ValueError(f"override must be key=value, got {raw!r}")
        k, v = raw.split("=", 1)
        key = k.strip()
        if not key:
            raise ValueError(f"override key must be non-empty, got {raw!r}")
        parts = [p for p in key.split(".") if p]
        cur = out
        for part in parts[:-1]:
            nxt = cur.get(part)
            if nxt is None:
                nxt = {}
                cur[part] = nxt
            if not isinstance(nxt, dict):
                raise ValueError(f"override path conflicts at {part!r}")
            cur = nxt
        cur[parts[-1]] = _coerce_scalar(v)
    return out


def sources_from_path(path: Path) -> list[ConfigSource]:
    """Load config sources from a file with optional `include` support.

    Includes are loaded first (so the including file overrides them).
    Supported schema:
      include: [relative/or/absolute/path.yml, ...]
    """
    path = path.expanduser().resolve()
    seen: set[Path] = set()

    def _walk(p: Path) -> list[ConfigSource]:
        rp = p.expanduser().resolve()
        if rp in seen:
            raise ValueError(f"include cycle detected at {rp}")
        seen.add(rp)
        src = from_file(rp)
        raw = loads_yaml(src.yaml_text)
        if raw is None:
            raw = {}
        if not isinstance(raw, dict):
            raise ValueError(f"config source {src.name} must be a mapping")

        inc = raw.get("include", [])
        inc_paths: list[Path] = []
        if inc is None:
            inc = []
        if isinstance(inc, str):
            inc = [inc]
        if not isinstance(inc, list) or not all(isinstance(x, str) for x in inc):
            raise ValueError("include must be a string or list[str]")
        for s in inc:
            ip = Path(s)
            if not ip.is_absolute():
                ip = rp.parent / ip
            inc_paths.append(ip)

        out: list[ConfigSource] = []
        for ip in inc_paths:
            out.extend(_walk(ip))
        out.append(src)
        return out

    return _walk(path)


def load_from_path(
    path: Path,
    *,
    overrides: dict[str, Any] | None = None,
) -> AppConfig:
    """Load config from a path (with includes), optionally applying overrides last."""
    sources = sources_from_path(path)
    if overrides:
        sources = [*sources, ConfigSource(name="<overrides>", yaml_text=dumps_yaml(overrides))]
    return load_from_sources(sources)

