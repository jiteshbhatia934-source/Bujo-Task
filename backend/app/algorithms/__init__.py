"""
Algorithms package — custom sorting, searching, and benchmarking utilities.

All algorithms are implemented manually (no built-in sorted() or list.sort()).
They operate on Task ORM instances and are fully independent from FastAPI.

Public API
----------
Sorting:
    merge_sort(tasks, key, reverse=False) -> list[Task]
    quick_sort(tasks, key, reverse=False) -> list[Task]
    get_key_function(sort_by)             -> Callable

Searching:
    linear_search(tasks, query, field)    -> list[Task]
    binary_search(tasks, query, field)    -> list[Task]

Benchmarking:
    benchmark_merge_sort(tasks, sort_by)                          -> BenchmarkResult
    benchmark_quick_sort(tasks, sort_by)                          -> BenchmarkResult
    benchmark_linear_search(tasks, query, field)                  -> BenchmarkResult
    benchmark_binary_search(tasks, query, field)                  -> BenchmarkResult
    run_all_benchmarks(tasks, sort_by, search_query, search_field) -> list[BenchmarkResult]
    BenchmarkResult                                                — TypedDict

Usage example:
    from app.algorithms import merge_sort, linear_search, get_key_function

    sorted_tasks = merge_sort(tasks, get_key_function("priority"))
    matches = linear_search(tasks, "login", "title")
"""

# --- Sorting ---
from app.algorithms.sorting import (
    merge_sort,
    quick_sort,
    get_key_function,
)

# --- Searching ---
from app.algorithms.searching import (
    linear_search,
    binary_search,
)

# --- Benchmarking ---
from app.algorithms.benchmark import (
    BenchmarkResult,
    benchmark_merge_sort,
    benchmark_quick_sort,
    benchmark_linear_search,
    benchmark_binary_search,
    run_all_benchmarks,
)

__all__ = [
    # Sorting
    "merge_sort",
    "quick_sort",
    "get_key_function",
    # Searching
    "linear_search",
    "binary_search",
    # Benchmarking
    "BenchmarkResult",
    "benchmark_merge_sort",
    "benchmark_quick_sort",
    "benchmark_linear_search",
    "benchmark_binary_search",
    "run_all_benchmarks",
]
