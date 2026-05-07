from __future__ import annotations

from typing import Any

from .engine import Migration, MigrationEngine


class MigrationRegistry:
    def __init__(self) -> None:
        self._migrations: list[Migration] = []

    def register(self, m: Migration) -> None:
        self._migrations.append(m)

    def engine(self) -> MigrationEngine:
        return MigrationEngine(self._migrations)


def default_registry() -> MigrationRegistry:
    r = MigrationRegistry()

    # v1 -> v2: rename cache.ttl_sec -> cache.ttl_seconds
    def v1_to_v2(cfg: dict[str, Any]) -> dict[str, Any]:
        out = dict(cfg)
        cache = out.get("cache")
        if isinstance(cache, dict) and "ttl_sec" in cache and "ttl_seconds" not in cache:
            c2 = dict(cache)
            c2["ttl_seconds"] = c2.pop("ttl_sec")
            out["cache"] = c2
        return out

    r.register(Migration(from_version=1, to_version=2, name="rename_ttl_sec", apply=v1_to_v2))

    # v2 -> v3: env string normalization
    def v2_to_v3(cfg: dict[str, Any]) -> dict[str, Any]:
        out = dict(cfg)
        env = out.get("env")
        if isinstance(env, str):
            out["env"] = env.strip().lower()
        return out

    r.register(Migration(from_version=2, to_version=3, name="normalize_env", apply=v2_to_v3))

    return r

