"""
Sorting algorithms — Insertion Sort, Merge Sort, and Quick Sort for Task objects / dictionaries.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.task import Task


_PRIORITY_ORDER: dict[str, int] = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "urgent": 4,
}


def _priority_key(task: Any) -> int:
    val = task.get("priority") if isinstance(task, dict) else (task.priority.value if hasattr(task.priority, "value") else task.priority)
    return _PRIORITY_ORDER.get(str(val).lower(), 0)


def _title_key(task: Any) -> str:
    val = task.get("title") if isinstance(task, dict) else getattr(task, "title", "")
    return (val or "").lower()


def _created_at_key(task: Any) -> datetime:
    val = task.get("created_at") if isinstance(task, dict) else getattr(task, "created_at", None)
    return val or datetime.min


def get_key_function(sort_by: str) -> Callable[[Any], Any]:
    keys: dict[str, Callable[[Any], Any]] = {
        "title": _title_key,
        "priority": _priority_key,
        "created_at": _created_at_key,
    }
    if sort_by not in keys:
        raise ValueError(
            f"Invalid sort_by value: {sort_by!r}. "
            f"Allowed values: {list(keys.keys())}"
        )
    return keys[sort_by]


def _get_val(record: Any, key: Any) -> Any:
    if callable(key):
        return key(record)
    if isinstance(record, dict):
        return record.get(key)
    return getattr(record, str(key), None)


# ---------------------------------------------------------------------------
# Insertion Sort
# ---------------------------------------------------------------------------

def insertion_sort(
    records: list[Any],
    key: Any,
    reverse: bool = False,
) -> list[Any]:
    """Sort records in place or return sorted list using Insertion Sort O(n²)."""
    sorted_records, _ = insertion_sort_with_count(records, key, reverse)
    return sorted_records


def insertion_sort_count(records: list[Any], key: Any) -> int:
    """Section 2 Task 5 wrapper: sorts in place and returns single integer comparison count."""
    _, count = insertion_sort_with_count(records, key)
    return count


def insertion_sort_with_count(
    records: list[Any],
    key: Any,
    reverse: bool = False,
) -> tuple[list[Any], int]:
    arr = list(records)
    n = len(arr)
    comparisons = 0

    for i in range(1, n):
        current = arr[i]
        current_key = _get_val(current, key)
        j = i - 1
        while j >= 0:
            comparisons += 1
            item_key = _get_val(arr[j], key)
            should_shift = (item_key > current_key) if not reverse else (item_key < current_key)
            if should_shift:
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = current

    # Mutate original list if possible
    if isinstance(records, list) and len(records) == len(arr):
        for idx, item in enumerate(arr):
            records[idx] = item

    return arr, comparisons


# ---------------------------------------------------------------------------
# Merge Sort
# ---------------------------------------------------------------------------

def merge_sort(
    tasks: list[Any],
    key: Any,
    reverse: bool = False,
) -> list[Any]:
    sorted_tasks, _ = merge_sort_with_count(tasks, key, reverse)
    return sorted_tasks


def merge_sort_with_count(
    tasks: list[Any],
    key: Any,
    reverse: bool = False,
) -> tuple[list[Any], int]:
    if len(tasks) <= 1:
        return list(tasks), 0

    mid = len(tasks) // 2
    left, count_left = merge_sort_with_count(tasks[:mid], key, reverse)
    right, count_right = merge_sort_with_count(tasks[mid:], key, reverse)

    merged, count_merge = _merge_with_count(left, right, key, reverse)
    return merged, count_left + count_right + count_merge


def _merge_with_count(
    left: list[Any],
    right: list[Any],
    key: Any,
    reverse: bool,
) -> tuple[list[Any], int]:
    result: list[Any] = []
    i = j = 0
    comparisons = 0

    while i < len(left) and j < len(right):
        comparisons += 1
        left_key = _get_val(left[i], key)
        right_key = _get_val(right[j], key)
        take_left = (left_key <= right_key) if not reverse else (left_key >= right_key)

        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result, comparisons


# ---------------------------------------------------------------------------
# Quick Sort
# ---------------------------------------------------------------------------

def quick_sort(
    tasks: list[Any],
    key: Any,
    reverse: bool = False,
) -> list[Any]:
    sorted_tasks, _ = quick_sort_with_count(tasks, key, reverse)
    return sorted_tasks


def quick_sort_with_count(
    tasks: list[Any],
    key: Any,
    reverse: bool = False,
) -> tuple[list[Any], int]:
    if len(tasks) <= 1:
        return list(tasks), 0

    pivot = tasks[len(tasks) // 2]
    pivot_key = _get_val(pivot, key)

    less: list[Any] = []
    equal: list[Any] = []
    greater: list[Any] = []
    comparisons = 0

    for task in tasks:
        comparisons += 1
        task_key = _get_val(task, key)
        if task_key < pivot_key:
            less.append(task)
        elif task_key == pivot_key:
            equal.append(task)
        else:
            greater.append(task)

    sorted_less, count_less = quick_sort_with_count(less, key, reverse)
    sorted_greater, count_greater = quick_sort_with_count(greater, key, reverse)

    total_comparisons = comparisons + count_less + count_greater

    if not reverse:
        return sorted_less + equal + sorted_greater, total_comparisons
    else:
        return sorted_greater + equal + sorted_less, total_comparisons
