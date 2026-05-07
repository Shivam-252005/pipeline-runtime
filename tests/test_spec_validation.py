from __future__ import annotations

import pytest

from pipeline_runtime.pipeline_spec import ProcessorSpec
from pipeline_runtime.spec_validation import validate_processor_list


def test_validate_processor_list_flags_unknowns() -> None:
    specs = [
        ProcessorSpec(op="require_keys", name="require_keys", priority=100, params={"keys": ["a"]}),
        ProcessorSpec(op="nope", name="nope", priority=100, params={}),
        ProcessorSpec(op="require_keys", name="require_keys", priority=100, params={"keys": "bad"}),  # type: ignore[arg-type]
    ]
    issues = validate_processor_list(specs)
    assert any(i.code == "unknown_processor" for i in issues)
    assert any(i.code == "type_error" for i in issues)

