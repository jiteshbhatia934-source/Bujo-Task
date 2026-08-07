"""
Searching algorithms — Linear Search and Binary Search for Task objects.

Both algorithms search a list of Task ORM instances and return all
tasks that match the given query string against a specified field.

Supported search fields:
    - title    : substring match (case-insensitive)
    - status   : exact ORM enum value match (e.g. "todo", "in_progress")
    - priority : exact ORM enum value match (e.g. "low", "medium", "high", "urgent")

Binary Search notes
-------------------
Binary Search requires the input list to be **sorted by the search field**
before it is called. Callers are responsible for this precondition (the
route handler sorts first with merge_sort, then searches).

Because tasks may have non-unique key values, Binary Search here locates
the first matching position and then expands left and right to collect all
contiguous matches — giving O(log n + k) total time where k is the number
of matches.

Algorithm complexity
--------------------
Linear Search
    Time : O(n) — must inspect every element in the worst case.
    Space: O(k) — only the result list.

Binary Search (on sorted input)
    Time : O(log n + k) — log n to locate, k to collect all matches.
    Space: O(k)         — only the result list.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.task import Task


# ---------------------------------------------------------------------------
# Field extraction helpers
# ---------------------------------------------------------------------------

def _get_field_value(task: "Task", field: str) -> str:
    """
    Extract the string value of `field` from a Task for comparison.

    For "title", the comparison is case-insensitive substring matching.
    For "status" and "priority", the ORM enum's .value attribute is used
    so comparisons work against the raw string stored in the database.

    Parameters
    ----------
    task  : Task ORM instance.
    field : One of "title", "status", "priority".

    Returns
    -------
    String representation of the field value (lower-cased).
    """
    raw = getattr(task, field, None)
    if raw is None:
        return ""
    # SQLAlchemy enums expose .value; plain strings are used as-is.
    if hasattr(raw, "value"):
        return str(raw.value).lower()
    return str(raw).lower()


def _validate_field(field: str) -> None:
    """Raise ValueError if field is not a supported search target."""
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
    """
    Find all tasks where `field` contains or matches `query` using Linear Search.

    Scans every element from left to right and collects all matches.
    No precondition on ordering — works on any list.

    Matching rules:
        - title    : case-insensitive substring match
        - status   : case-insensitive exact match against the ORM enum value
        - priority : case-insensitive exact match against the ORM enum value

    Time complexity : O(n) — visits every element.
    Space complexity: O(k) — k is the number of matched tasks.

    Parameters
    ----------
    tasks : List of Task ORM instances to search.
    query : The search string.
    field : The Task attribute to search against ("title", "status", "priority").

    Returns
    -------
    List of Task instances whose `field` matches `query`.

    Raises
    ------
    ValueError if `field` is not a supported search target.
    """
    _validate_field(field)
    query_lower = query.lower()
    results: list["Task"] = []

    for task in tasks:
        value = _get_field_value(task, field)
        if field == "title":
            # Substring match for title searches.
            if query_lower in value:
                results.append(task)
        else:
            # Exact match for enum fields (status, priority).
            if value == query_lower:
                results.append(task)

    return results


# ---------------------------------------------------------------------------
# Binary Search
# ---------------------------------------------------------------------------

def binary_search(
    tasks: list["Task"],
    query: str,
    field: str = "title",
) -> list["Task"]:
    """
    Find all tasks where `field` matches `query` using Binary Search.

    **Precondition**: `tasks` must be sorted by `field` in ascending order.
    If the list is not sorted, results are undefined.

    For "title", this performs an exact case-insensitive match
    (not substring) because Binary Search requires a strict ordering
    contract. Use Linear Search if you need substring matching on unsorted
    data.

    Steps:
        1. Binary-search for any element whose key equals `query`.
        2. Walk left from that position to find the first match.
        3. Walk right to find all subsequent matches.

    Time complexity : O(log n + k) — n elements, k matches.
    Space complexity: O(k)         — result list only.

    Parameters
    ----------
    tasks : Task list sorted ascending by `field`.
    query : The search string (exact match, case-insensitive).
    field : The Task attribute to search against ("title", "status", "priority").

    Returns
    -------
    List of Task instances whose `field` exactly matches `query`.
    An empty list if no match is found.

    Raises
    ------
    ValueError if `field` is not a supported search target.
    """
    _validate_field(field)

    if not tasks:
        return []

    query_lower = query.lower()

    # --- Phase 1: Binary search for *any* matching index ---
    lo, hi = 0, len(tasks) - 1
    match_index: int = -1

    while lo <= hi:
        mid = (lo + hi) // 2
        mid_value = _get_field_value(tasks[mid], field)

        if mid_value == query_lower:
            match_index = mid
            break
        elif mid_value < query_lower:
            lo = mid + 1
        else:
            hi = mid - 1

    # If no match was found at all, return empty.
    if match_index == -1:
        return []

    # --- Phase 2: Expand to collect all contiguous matches ---
    # Walk left to find the first matching element.
    left = match_index
    while left > 0 and _get_field_value(tasks[left - 1], field) == query_lower:
        left -= 1

    # Walk right to find the last matching element.
    right = match_index
    while right < len(tasks) - 1 and _get_field_value(tasks[right + 1], field) == query_lower:
        right += 1

    return tasks[left : right + 1]
