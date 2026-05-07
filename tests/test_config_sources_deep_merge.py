from __future__ import annotations

from pipeline_runtime.config_sources import from_text, load_from_sources


def test_load_from_sources_deep_merges_nested_maps() -> None:
    a = from_text(
        "a",
        """
env: dev
cache:
  ttl_sec: 30
strict: true
""".lstrip(),
    )
    b = from_text(
        "b",
        """
cache:
  ttl_sec: 5
""".lstrip(),
    )

    cfg = load_from_sources([a, b])
    assert cfg.env == "dev"
    assert cfg.strict is True
    assert cfg.cache_ttl_sec == 5

