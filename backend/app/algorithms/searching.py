"""
Searching algorithms — Linear Search and Binary Search for Task objects / dictionaries.
"""

from __future__ import annotations
from typing import Any


def _get_val(record: Any, key: Any) -> Any:
    if callable(key):
        return key(record)
    if isinstance(record, dict):
        return record.get(key)
    return getattr(record, str(key), None)


def linear_search(
    records: list[Any],
    target_value: Any,
    key: Any = "title",
) -> Any:
    """Scan every record in order and return index of first match, or -1 if absent."""
    for idx, rec in enumerate(records):
        val = _get_val(rec, key)
        if val == target_value or (isinstance(val, str) and target_value.lower() in val.lower()):
            return idx
    return -1


def linear_search_count(
    records: list[Any],
    target_value: Any,
    key: Any = "title",
) -> dict[str, int]:
    """Section 2 Task 5 wrapper: returns {"index": int, "comparison_count": int}."""
    comparisons = 0
    found_idx = -1

    for idx, rec in enumerate(records):
        comparisons += 1
        val = _get_val(rec, key)
        if val == target_value or (isinstance(val, str) and target_value.lower() in val.lower()):
            found_idx = idx
            break

    return {"index": found_idx, "comparison_count": comparisons}


def binary_search(
    sorted_records: list[Any],
    target_value: Any,
    key: Any = "title",
) -> Any:
    """Binary search on sorted list, returns index of matching record or -1 if absent."""
    res = binary_search_count(sorted_records, target_value, key)
    return res["index"]


def binary_search_count(
    sorted_records: list[Any],
    target_value: Any,
    key: Any = "title",
) -> dict[str, int]:
    """Section 2 Task 5 wrapper: returns {"index": int, "comparison_count": int}."""
    if not sorted_records:
        return {"index": -1, "comparison_count": 0}

    lo, hi = 0, len(sorted_records) - 1
    target_str = str(target_value).lower()
    comparisons = 0
    found_idx = -1

    while lo <= hi:
        comparisons += 1
        mid = (lo + hi) // 2
        mid_val = str(_get_val(sorted_records[mid], key)).lower()

        if mid_val == target_str:
            found_idx = mid
            break
        elif mid_val < target_str:
            lo = mid + 1
        else:
            hi = mid - 1

    return {"index": found_idx, "comparison_count": comparisons}
