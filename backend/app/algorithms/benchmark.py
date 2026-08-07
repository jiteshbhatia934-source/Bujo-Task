"""
Benchmark utilities — measure execution time and comparison counts for sorting and searching algorithms.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, TypedDict

from app.algorithms.sorting import (
    insertion_sort_count,
    merge_sort_with_count,
    quick_sort_with_count,
    get_key_function,
)
from app.algorithms.searching import (
    linear_search_count,
    binary_search_count,
)

if TYPE_CHECKING:
    from app.models.task import Task


class BenchmarkResult(TypedDict):
    algorithm: str
    field: str
    dataset_size: int
    elapsed_ms: float
    comparison_count: int
    result_count: int


def benchmark_insertion_sort(tasks: list["Task"], sort_by: str = "title") -> BenchmarkResult:
    key = get_key_function(sort_by)
    start = time.perf_counter()
    count = insertion_sort_count(tasks, key)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="insertion_sort",
        field=sort_by,
        dataset_size=len(tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        comparison_count=count,
        result_count=len(tasks),
    )


def benchmark_merge_sort(tasks: list["Task"], sort_by: str = "title") -> BenchmarkResult:
    key = get_key_function(sort_by)
    start = time.perf_counter()
    result, count = merge_sort_with_count(tasks, key)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="merge_sort",
        field=sort_by,
        dataset_size=len(tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        comparison_count=count,
        result_count=len(result),
    )


def benchmark_quick_sort(tasks: list["Task"], sort_by: str = "title") -> BenchmarkResult:
    key = get_key_function(sort_by)
    start = time.perf_counter()
    result, count = quick_sort_with_count(tasks, key)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="quick_sort",
        field=sort_by,
        dataset_size=len(tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        comparison_count=count,
        result_count=len(result),
    )


def benchmark_linear_search(tasks: list["Task"], query: str, field: str = "title") -> BenchmarkResult:
    start = time.perf_counter()
    res = linear_search_count(tasks, query, field)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="linear_search",
        field=field,
        dataset_size=len(tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        comparison_count=res["comparison_count"],
        result_count=1 if res["index"] != -1 else 0,
    )


def benchmark_binary_search(tasks: list["Task"], query: str, field: str = "title") -> BenchmarkResult:
    key = get_key_function(field)
    sorted_tasks, _ = merge_sort_with_count(tasks, key)

    start = time.perf_counter()
    res = binary_search_count(sorted_tasks, query, field)
    elapsed = time.perf_counter() - start

    return BenchmarkResult(
        algorithm="binary_search",
        field=field,
        dataset_size=len(sorted_tasks),
        elapsed_ms=round(elapsed * 1000, 4),
        comparison_count=res["comparison_count"],
        result_count=1 if res["index"] != -1 else 0,
    )


def run_all_benchmarks(
    tasks: list["Task"],
    sort_by: str = "title",
    search_query: str = "",
    search_field: str = "title",
) -> list[BenchmarkResult]:
    return [
        benchmark_insertion_sort(tasks, sort_by),
        benchmark_merge_sort(tasks, sort_by),
        benchmark_quick_sort(tasks, sort_by),
        benchmark_linear_search(tasks, search_query, search_field),
        benchmark_binary_search(tasks, search_query, search_field),
    ]
