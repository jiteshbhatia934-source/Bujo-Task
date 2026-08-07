"""
Algorithms package — custom sorting, searching, and benchmarking utilities.
"""

from app.algorithms.sorting import (
    insertion_sort,
    merge_sort,
    quick_sort,
    get_key_function,
)
from app.algorithms.searching import (
    linear_search,
    binary_search,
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
    "merge_sort",
    "quick_sort",
    "get_key_function",
    "linear_search",
    "binary_search",
    "BenchmarkResult",
    "benchmark_insertion_sort",
    "benchmark_merge_sort",
    "benchmark_quick_sort",
    "benchmark_linear_search",
    "benchmark_binary_search",
    "run_all_benchmarks",
]
