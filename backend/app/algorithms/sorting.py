"""
Sorting algorithms — Merge Sort and Quick Sort for Task objects.

Both algorithms operate on a list of Task ORM instances and sort them
by a caller-supplied key function, making them reusable for any field.

Supported sort keys (enforced by callers, not this module):
    - title       : alphabetical, case-insensitive
    - priority    : low → medium → high → urgent
    - created_at  : oldest first

Algorithm complexity
--------------------
Merge Sort
    Time : O(n log n) — best, average, and worst case
    Space: O(n)       — requires auxiliary arrays during merge

Quick Sort
    Time : O(n log n) average, O(n²) worst case (sorted/reverse-sorted input)
    Space: O(log n)   average stack depth (in-place partitioning)

Neither algorithm uses Python's built-in sorted() or list.sort().
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable

# TYPE_CHECKING guard avoids a circular import at runtime; Task is only
# needed for the type annotation string hints.
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.task import Task


# ---------------------------------------------------------------------------
# Priority ordering helper
# ---------------------------------------------------------------------------

# Map ORM priority enum values to integers so we can compare them numerically.
# Lower integer = lower urgency.
_PRIORITY_ORDER: dict[str, int] = {
    "low": 0,
    "medium": 1,
    "high": 2,
    "urgent": 3,
}


def _priority_key(task: "Task") -> int:
    """Return a numeric sort key for a task's priority field."""
    return _PRIORITY_ORDER.get(str(task.priority.value if hasattr(task.priority, "value") else task.priority), 0)


def _title_key(task: "Task") -> str:
    """Return a lowercase title key for case-insensitive alphabetical sort."""
    return (task.title or "").lower()


def _created_at_key(task: "Task") -> datetime:
    """Return the created_at timestamp, falling back to epoch if None."""
    return task.created_at or datetime.min


def get_key_function(sort_by: str) -> Callable[["Task"], Any]:
    """
    Return the appropriate key extractor for the given sort field name.

    Parameters
    ----------
    sort_by : One of "title", "priority", "created_at".

    Returns
    -------
    A callable that accepts a Task and returns its sort key value.

    Raises
    ------
    ValueError if sort_by is not a recognised field.
    """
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
# Merge Sort
# ---------------------------------------------------------------------------

def merge_sort(
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> list["Task"]:
    """
    Sort a list of Task objects using the Merge Sort algorithm.

    Merge Sort is a divide-and-conquer algorithm:
        1. Divide the list in half recursively until each sub-list has ≤ 1 element.
        2. Merge adjacent sub-lists back together in sorted order.

    Time complexity : O(n log n) — guaranteed for all input distributions.
    Space complexity: O(n)       — allocates new lists during the merge phase.

    Parameters
    ----------
    tasks   : List of Task ORM instances to sort (not mutated).
    key     : Function that extracts the sort key from a Task.
    reverse : If True, sort in descending order.

    Returns
    -------
    A new list containing all tasks in sorted order.
    """
    # Base case: a list of 0 or 1 elements is already sorted.
    if len(tasks) <= 1:
        return list(tasks)

    # --- Divide ---
    mid = len(tasks) // 2
    left = merge_sort(tasks[:mid], key, reverse)
    right = merge_sort(tasks[mid:], key, reverse)

    # --- Conquer (merge) ---
    return _merge(left, right, key, reverse)


def _merge(
    left: list["Task"],
    right: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool,
) -> list["Task"]:
    """
    Merge two sorted sub-lists into a single sorted list.

    Parameters
    ----------
    left, right : Already-sorted Task sub-lists.
    key         : Sort key extractor.
    reverse     : Whether to merge in descending order.

    Returns
    -------
    A new list with all elements from both sub-lists in sorted order.
    """
    result: list["Task"] = []
    i = j = 0

    while i < len(left) and j < len(right):
        left_key = key(left[i])
        right_key = key(right[j])

        # Determine which element should come first.
        take_left = (left_key <= right_key) if not reverse else (left_key >= right_key)

        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # Append any remaining elements (at most one sub-list will have leftovers).
    result.extend(left[i:])
    result.extend(right[j:])
    return result


# ---------------------------------------------------------------------------
# Quick Sort
# ---------------------------------------------------------------------------

def quick_sort(
    tasks: list["Task"],
    key: Callable[["Task"], Any],
    reverse: bool = False,
) -> list["Task"]:
    """
    Sort a list of Task objects using the Quick Sort algorithm.

    Quick Sort is a divide-and-conquer algorithm:
        1. Pick a pivot element (middle element used here to avoid O(n²) on
           already-sorted input).
        2. Partition remaining elements into "less than", "equal", and
           "greater than" the pivot.
        3. Recursively sort the two outer partitions and concatenate.

    Time complexity : O(n log n) average — O(n²) worst case (degenerate pivot).
    Space complexity: O(log n)   average stack depth.

    This implementation creates new sub-lists rather than sorting in-place
    to keep the function pure (no mutation of the input list).

    Parameters
    ----------
    tasks   : List of Task ORM instances to sort (not mutated).
    key     : Function that extracts the sort key from a Task.
    reverse : If True, sort in descending order.

    Returns
    -------
    A new list containing all tasks in sorted order.
    """
    # Base case: a list of 0 or 1 elements is already sorted.
    if len(tasks) <= 1:
        return list(tasks)

    # Choose the middle element as pivot to minimise worst-case behaviour
    # on already-sorted or reverse-sorted input.
    pivot = tasks[len(tasks) // 2]
    pivot_key = key(pivot)

    less: list["Task"] = []
    equal: list["Task"] = []
    greater: list["Task"] = []

    for task in tasks:
        task_key = key(task)
        if task_key < pivot_key:
            less.append(task)
        elif task_key == pivot_key:
            equal.append(task)
        else:
            greater.append(task)

    if not reverse:
        # Ascending: less → equal → greater
        return quick_sort(less, key, reverse) + equal + quick_sort(greater, key, reverse)
    else:
        # Descending: greater → equal → less
        return quick_sort(greater, key, reverse) + equal + quick_sort(less, key, reverse)
