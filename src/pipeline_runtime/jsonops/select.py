from __future__ import annotations

from typing import Any

from ..processors.paths import get_path, set_path


class ProjectionError(ValueError):
    pass


def project_paths(obj: dict[str, Any], paths: list[str], *, strict: bool = False) -> dict[str, Any]:
    """Project a subset of paths from an object into a new object.

    This is similar to the built-in processor `select_paths`, but provided as a
    pure helper for library callers.
    """
    out: dict[str, Any] = {}
    for p in paths:
        try:
            val = get_path(obj, p)
        except KeyError:
            if strict:
                raise
            continue
        out = set_path(out, p, val)
    return out

