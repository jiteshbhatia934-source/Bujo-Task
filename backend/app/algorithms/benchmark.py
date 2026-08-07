"""
Benchmark utilities — measure execution time of sorting and searching algorithms.

Uses time.perf_counter() for high-resolution, process-wide timing.
All functions are pure: they do not persist state or modify any Task list.

Returned BenchmarkResult dictionaries are JSON-serialisable and ready to
be returned directly from API route handlers.

Data structure
--------------
BenchmarkResult (TypedDict):
    algorithm     : str   — name of the algorithm measured
    field         : str   — sort/search field used
    dataset_size  : int   — number of tasks in the input list
    elapsed_ms    : float — wall-clock time in milliseconds (rounded to 4 dp)
    result_count  : int   — number of items in the output (len of returned list)
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, TypedDict

from app.algorithms.sorting import merge_sort, quick_sort, get_key_function
from app.algorithms.searching import linear_search, binary_search

if TYPE_CHECKING:
    from app.models.task import Task


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

class BenchmarkResult(TypedDict):
    """Schema for a single algorithm benchmark measurement."""
    algorithm: str
    field: str
    dataset_size: int
    elapsed_ms: float
    result_count: int


# ---------------------------------------------------------------------------
# Individual benchmark helpers
# ---------------------------------------------------------------------------

def benchmark_merge_sort(
    tasks: list["Task"],
    sort_by: str = "title",
) -> BenchmarkResult:
    """
    Measure the time taken by merge_sort on the given task list.

    Parameters
    ----------
    tasks   : Input list of Task ORM instances.
    sort_by : Field to sort by ("title", "priority", or "created_at").

    Returns
    -------
    BenchmarkResult with timing data and output size.
    """
    key = get_key_function(sort_by)

    start = time.perf_counter()
    result = merge_sort(tasks, key)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="merge_sort",
        field=sort_by,
        dataset_size=len(tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        result_count=len(result),
    )


def benchmark_quick_sort(
    tasks: list["Task"],
    sort_by: str = "title",
) -> BenchmarkResult:
    """
    Measure the time taken by quick_sort on the given task list.

    Parameters
    ----------
    tasks   : Input list of Task ORM instances.
    sort_by : Field to sort by ("title", "priority", or "created_at").

    Returns
    -------
    BenchmarkResult with timing data and output size.
    """
    key = get_key_function(sort_by)

    start = time.perf_counter()
    result = quick_sort(tasks, key)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="quick_sort",
        field=sort_by,
        dataset_size=len(tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        result_count=len(result),
    )


def benchmark_linear_search(
    tasks: list["Task"],
    query: str,
    field: str = "title",
) -> BenchmarkResult:
    """
    Measure the time taken by linear_search on the given task list.

    Parameters
    ----------
    tasks : Input list of Task ORM instances (any order).
    query : The search term.
    field : Field to search ("title", "status", or "priority").

    Returns
    -------
    BenchmarkResult with timing data and number of matches found.
    """
    start = time.perf_counter()
    result = linear_search(tasks, query, field)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="linear_search",
        field=field,
        dataset_size=len(tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        result_count=len(result),
    )


def benchmark_binary_search(
    tasks: list["Task"],
    query: str,
    field: str = "title",
) -> BenchmarkResult:
    """
    Measure the time taken by binary_search on the given task list.

    The list is pre-sorted by `field` using merge_sort before timing begins
    (sorting time is excluded from the measurement so we benchmark only the
    search itself).

    Parameters
    ----------
    tasks : Input list of Task ORM instances (will be sorted internally).
    query : The search term (exact match).
    field : Field to search ("title", "status", or "priority").

    Returns
    -------
    BenchmarkResult with timing data and number of matches found.
    """
    # Sort first — this cost is excluded from the benchmark.
    key = get_key_function(field)
    sorted_tasks = merge_sort(tasks, key)

    start = time.perf_counter()
    result = binary_search(sorted_tasks, query, field)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="binary_search",
        field=field,
        dataset_size=len(sorted_tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        result_count=len(result),
    )


# ---------------------------------------------------------------------------
# Composite benchmark — run all four algorithms and return together
# ---------------------------------------------------------------------------

def run_all_benchmarks(
    tasks: list["Task"],
    sort_by: str = "title",
    search_query: str = "",
    search_field: str = "title",
) -> list[BenchmarkResult]:
    """
    Run all four algorithms and return a list of BenchmarkResult objects.

    Sorting algorithms are benchmarked with `sort_by`.
    Searching algorithms are benchmarked with `search_query` on `search_field`.

    Parameters
    ----------
    tasks        : Task list loaded from the database.
    sort_by      : Field used for sorting benchmarks.
    search_query : Query string used for searching benchmarks.
    search_field : Field used for searching benchmarks.

    Returns
    -------
    List of four BenchmarkResult entries (merge_sort, quick_sort,
    linear_search, binary_search).
    """
    return [
        benchmark_merge_sort(tasks, sort_by),
        benchmark_quick_sort(tasks, sort_by),
        benchmark_linear_search(tasks, search_query, search_field),
        benchmark_binary_search(tasks, search_query, search_field),
    ]
