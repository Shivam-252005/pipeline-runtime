from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


class MigrationError(RuntimeError):
    pass


Transform = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class Migration:
    from_version: int
    to_version: int
    name: str
    apply: Transform


class MigrationEngine:
    def __init__(self, migrations: list[Migration]) -> None:
        self._migrations = list(migrations)

    def available(self) -> list[Migration]:
        return list(self._migrations)

    def upgrade(self, cfg: dict[str, Any], *, target_version: int) -> dict[str, Any]:
        cur = int(cfg.get("version", 1))
        out = dict(cfg)
        # apply stepwise upgrades
        while cur < target_version:
            step = self._find_step(cur)
            if step is None:
                raise MigrationError(f"no migration from version {cur}")
            out = step.apply(out)
            out["version"] = step.to_version
            cur = step.to_version
        return out

    def _find_step(self, from_version: int) -> Migration | None:
        cands = [m for m in self._migrations if m.from_version == from_version]
        if not cands:
            return None
        # pick smallest to_version for deterministic step
        return sorted(cands, key=lambda m: m.to_version)[0]

