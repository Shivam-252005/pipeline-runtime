from __future__ import annotations

from pathlib import Path

import pytest

from pipeline_runtime.pipeline import Pipeline
from pipeline_runtime.pipeline_spec import SpecError, build_registry_from_spec, load_pipeline_spec


def test_pipeline_spec_builds_registry_and_runs(tmp_path: Path) -> None:
    cfg = tmp_path / "p.yml"
    cfg.write_text(
        """
env: dev
cache: {ttl_sec: 0}
strict: true
processors:
  - op: cast_fields
    priority: 10
    params:
      mapping: {x: int}
  - op: redact_paths
    priority: 20
    params:
      paths: ["token"]
      replacement: "***"
""".lstrip(),
        encoding="utf-8",
    )

    spec = load_pipeline_spec(cfg)
    reg = build_registry_from_spec(spec)
    out = Pipeline(spec.cfg, reg).run({"x": "2", "token": "t"})
    assert out["x"] == 2
    assert out["token"] == "***"


def test_pipeline_spec_unknown_op_is_error(tmp_path: Path) -> None:
    cfg = tmp_path / "p.yml"
    cfg.write_text(
        """
env: dev
cache: {ttl_sec: 0}
strict: true
processors:
  - op: nope
    params: {}
""".lstrip(),
        encoding="utf-8",
    )
    spec = load_pipeline_spec(cfg)
    with pytest.raises(SpecError):
        _ = build_registry_from_spec(spec)

