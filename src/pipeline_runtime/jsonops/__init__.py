from __future__ import annotations

"""JSON object operations.

This package contains dependency-free helpers for manipulating JSON-like data.

Design goals:
- deterministic results
- explicit behavior (no surprising implicit conversions)
- functional style (avoid mutating inputs)

Most functions operate on JSON objects:
- `dict[str, Any]` values where keys are strings and values are JSON-serializable.
"""

from .flatten import flatten_object, unflatten_object
from .merge import deep_merge_objects, merge_objects
from .patch import apply_patch_ops, diff_objects
from .select import project_paths
from .strings import normalize_strings, redact_strings

__all__ = [
    "apply_patch_ops",
    "deep_merge_objects",
    "diff_objects",
    "flatten_object",
    "merge_objects",
    "normalize_strings",
    "project_paths",
    "redact_strings",
    "unflatten_object",
]

