from __future__ import annotations

import pytest

from pipeline_runtime.migrations.engine import MigrationError
from pipeline_runtime.migrations.registry import default_registry


def test_upgrade_applies_steps() -> None:
    r = default_registry().engine()
    cfg = {"version": 1, "env": " Dev ", "cache": {"ttl_sec": 5}}
    out = r.upgrade(cfg, target_version=3)
    assert out["version"] == 3
    assert out["env"] == "dev"
    assert out["cache"]["ttl_seconds"] == 5


def test_upgrade_noop_if_already_target() -> None:
    r = default_registry().engine()
    cfg = {"version": 3, "env": "prod"}
    out = r.upgrade(cfg, target_version=3)
    assert out == cfg


def test_missing_migration_raises() -> None:
    r = default_registry().engine()
    with pytest.raises(MigrationError):
        r.upgrade({"version": 99}, target_version=100)

