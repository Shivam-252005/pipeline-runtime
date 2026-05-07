from __future__ import annotations

from pathlib import Path

import pytest

from pipeline_runtime.config_sources import load_from_path, overrides_from_kv, sources_from_path


def test_sources_from_path_expands_includes(tmp_path: Path) -> None:
    base = tmp_path / "base.yml"
    base.write_text("env: prod\ncache: {ttl_sec: 10}\nstrict: true\n", encoding="utf-8")

    child = tmp_path / "child.yml"
    child.write_text(f"include: ['{base.name}']\ncache: {{ttl_sec: 1}}\n", encoding="utf-8")

    sources = sources_from_path(child)
    assert [Path(s.name).name for s in sources] == ["base.yml", "child.yml"]

    cfg = load_from_path(child)
    assert cfg.env == "prod"
    assert cfg.cache_ttl_sec == 1


def test_sources_from_path_cycle_is_rejected(tmp_path: Path) -> None:
    a = tmp_path / "a.yml"
    b = tmp_path / "b.yml"
    a.write_text("include: ['b.yml']\n", encoding="utf-8")
    b.write_text("include: ['a.yml']\n", encoding="utf-8")
    with pytest.raises(ValueError):
        sources_from_path(a)


def test_overrides_from_kv_parses_nested_values_and_types() -> None:
    ov = overrides_from_kv(["cache.ttl_sec=5", "strict=false", "env=staging"])
    assert ov == {"cache": {"ttl_sec": 5}, "strict": False, "env": "staging"}

