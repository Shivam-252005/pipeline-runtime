from __future__ import annotations

from pipeline_runtime.processors.collections import (
    SortOptions,
    list_append,
    list_compact,
    list_filter_regex,
    list_map_strings,
    list_sort_strings,
    list_unique,
)


def test_list_append_and_unique() -> None:
    p = {"tags": ["a", "b", "a"]}
    out = list_append("tags", ["c", "a"])(p)
    out2 = list_unique("tags")(out)
    assert out2["tags"] == ["a", "b", "c"]


def test_list_sort_strings() -> None:
    p = {"x": ["b", "A", "c"]}
    out = list_sort_strings("x", options=SortOptions(case_insensitive=True))(p)
    assert out["x"] == ["A", "b", "c"]


def test_list_filter_regex_and_map_and_compact() -> None:
    p = {"x": ["  a1 ", "b2", "c3", "", None]}  # type: ignore[list-item]
    out = list_filter_regex("x", r"\d$")(p)
    out = list_map_strings("x", strip=True, lower=True)(out)
    out = list_compact("x")(out)
    assert out["x"] == ["a1", "b2", "c3"]

