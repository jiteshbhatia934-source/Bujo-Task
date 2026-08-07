"""
Sorting algorithms — Insertion Sort, Merge Sort, and Quick Sort for Task objects.

All algorithms operate on a list of Task ORM instances and sort them
by a caller-supplied key function, making them reusable for any field.

Supported sort keys:
    - title       : alphabetical, case-insensitive
    - priority    : low -> medium -> high -> urgent
    - created_at  : oldest first

Algorithm complexity
--------------------
Insertion Sort
    Time : O(n²) worst and average, O(n) best case
    Space: O(n) (pure return array)

Merge Sort
    Time : O(n log n) best, average, and worst case
    Space: O(n) auxiliary arrays

Quick Sort
    Time : O(n log n) average, O(n²) worst case
    Space: O(log n) stack depth
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.task import Task


_PRIORITY_ORDER: dict[str, int] = {
    "low": 0,
    "medium": 1,
    "high": 2,
    "urgent": 3,
}


def _priority_key(task: "Task") -> int:
    return _PRIORITY_ORDER.get(str(task.priority.value if hasattr(task.priority, "value") else task.priority).lower(), 0)


def _title_key(task: "Task") -> str:
    return (task.title or "").lower()


def _created_at_key(task: "Task") -> datetime:
    return task.created_at or datetime.min


def get_key_function(sort_by: str) -> Callable[["Task"], Any]:
    keys: dict[str, Callable[["Task"], Any]] = {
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


# ---------------------------------------------------------------------------
# Insertion Sort
# ---------------------------------------------------------------------------

def insertion_sort(
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> list["Task"]:
    """Sort tasks using Insertion Sort O(n²)."""
    sorted_tasks, _ = insertion_sort_with_count(tasks, key, reverse)
    return sorted_tasks


def insertion_sort_with_count(
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> tuple[list["Task"], int]:
    """Sort tasks using Insertion Sort and return (sorted_list, comparison_count)."""
    arr = list(tasks)
    n = len(arr)
    comparisons = 0

    for i in range(1, n):
        current = arr[i]
        current_key = key(current)
        j = i - 1
        while j >= 0:
            comparisons += 1
            item_key = key(arr[j])
            should_shift = (item_key > current_key) if not reverse else (item_key < current_key)
            if should_shift:
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = current

    return arr, comparisons


# ---------------------------------------------------------------------------
# Merge Sort
# ---------------------------------------------------------------------------

def merge_sort(
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> list["Task"]:
    """Sort tasks using Merge Sort O(n log n)."""
    sorted_tasks, _ = merge_sort_with_count(tasks, key, reverse)
    return sorted_tasks


def merge_sort_with_count(
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> tuple[list["Task"], int]:
    """Sort tasks using Merge Sort and return (sorted_list, comparison_count)."""
    if len(tasks) <= 1:
        return list(tasks), 0

    mid = len(tasks) // 2
    left, count_left = merge_sort_with_count(tasks[:mid], key, reverse)
    right, count_right = merge_sort_with_count(tasks[mid:], key, reverse)

    merged, count_merge = _merge_with_count(left, right, key, reverse)
    return merged, count_left + count_right + count_merge


def _merge_with_count(
    left: list["Task"],
    right: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool,
) -> tuple[list["Task"], int]:
    result: list["Task"] = []
    i = j = 0
    comparisons = 0

    while i < len(left) and j < len(right):
        comparisons += 1
        left_key = key(left[i])
        right_key = key(right[j])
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
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> list["Task"]:
    """Sort tasks using Quick Sort O(n log n)."""
    sorted_tasks, _ = quick_sort_with_count(tasks, key, reverse)
    return sorted_tasks


def quick_sort_with_count(
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> tuple[list["Task"], int]:
    """Sort tasks using Quick Sort and return (sorted_list, comparison_count)."""
    if len(tasks) <= 1:
        return list(tasks), 0

    pivot = tasks[len(tasks) // 2]
    pivot_key = key(pivot)

    less: list["Task"] = []
    equal: list["Task"] = []
    greater: list["Task"] = []
    comparisons = 0

    for task in tasks:
        comparisons += 1
        task_key = key(task)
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
