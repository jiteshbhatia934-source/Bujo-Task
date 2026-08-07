"""
Searching algorithms — Linear Search and Binary Search for Task objects.

Both algorithms search a list of Task ORM instances and return all
tasks that match the given query string against a specified field.

Supported search fields:
    - title    : substring match (linear) / exact match (binary)
    - status   : exact ORM enum value match
    - priority : exact ORM enum value match
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.task import Task


def _get_field_value(task: "Task", field: str) -> str:
    raw = getattr(task, field, None)
    if raw is None:
        return ""
    if hasattr(raw, "value"):
        return str(raw.value).lower()
    return str(raw).lower()


def _validate_field(field: str) -> None:
    allowed = {"title", "status", "priority"}
    if field not in allowed:
        raise ValueError(
            f"Invalid search field: {field!r}. Allowed values: {sorted(allowed)}"
        )


# ---------------------------------------------------------------------------
# Linear Search
# ---------------------------------------------------------------------------

def linear_search(
    tasks: list["Task"],
    query: str,
    field: str = "title",
) -> list["Task"]:
    """Find all matching tasks using Linear Search O(n)."""
    matches, _ = linear_search_with_count(tasks, query, field)
    return matches


def linear_search_with_count(
    tasks: list["Task"],
    query: str,
    field: str = "title",
) -> tuple[list["Task"], int]:
    """Find matching tasks using Linear Search and return (matches, comparison_count)."""
    _validate_field(field)
    query_lower = query.lower()
    results: list["Task"] = []
    comparisons = 0

    for task in tasks:
        comparisons += 1
        value = _get_field_value(task, field)
        if field == "title":
            if query_lower in value:
                results.append(task)
        else:
            if value == query_lower:
                results.append(task)

    return results, comparisons


# ---------------------------------------------------------------------------
# Binary Search
# ---------------------------------------------------------------------------

def binary_search(
    tasks: list["Task"],
    query: str,
    field: str = "title",
) -> list["Task"]:
    """Find matching tasks using Binary Search O(log n + k) on sorted input."""
    matches, _ = binary_search_with_count(tasks, query, field)
    return matches


def binary_search_with_count(
    tasks: list["Task"],
    query: str,
    field: str = "title",
) -> tuple[list["Task"], int]:
    """Find matching tasks using Binary Search and return (matches, comparison_count)."""
    _validate_field(field)

    if not tasks:
        return [], 0

    query_lower = query.lower()
    lo, hi = 0, len(tasks) - 1
    match_index: int = -1
    comparisons = 0

    while lo <= hi:
        comparisons += 1
        mid = (lo + hi) // 2
        mid_value = _get_field_value(tasks[mid], field)

        if mid_value == query_lower:
            match_index = mid
            break
        elif mid_value < query_lower:
            lo = mid + 1
        else:
            hi = mid - 1

    if match_index == -1:
        return [], comparisons

    left = match_index
    while left > 0:
        comparisons += 1
        if _get_field_value(tasks[left - 1], field) == query_lower:
            left -= 1
        else:
            break

    right = match_index
    while right < len(tasks) - 1:
        comparisons += 1
        if _get_field_value(tasks[right + 1], field) == query_lower:
            right += 1
        else:
            break

    return tasks[left : right + 1], comparisons
