"""
Algorithms package — custom sorting, searching, and benchmarking utilities.
"""

from app.algorithms.sorting import (
    insertion_sort,
    insertion_sort_count,
    merge_sort,
    quick_sort,
    get_key_function,
)
from app.algorithms.searching import (
    linear_search,
    linear_search_count,
    binary_search,
    binary_search_count,
)
from app.algorithms.benchmark import (
    BenchmarkResult,
    benchmark_insertion_sort,
    benchmark_merge_sort,
    benchmark_quick_sort,
    benchmark_linear_search,
    benchmark_binary_search,
    run_all_benchmarks,
)

__all__ = [
    "insertion_sort",
    "insertion_sort_count",
    "merge_sort",
    "quick_sort",
    "get_key_function",
    "linear_search",
    "linear_search_count",
    "binary_search",
    "binary_search_count",
    "BenchmarkResult",
    "benchmark_insertion_sort",
    "benchmark_merge_sort",
    "benchmark_quick_sort",
    "benchmark_linear_search",
    "benchmark_binary_search",
    "run_all_benchmarks",
]
