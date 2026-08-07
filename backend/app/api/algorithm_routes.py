"""
Algorithm routes — sorting, searching, and benchmarking endpoints for tasks.

Base path (set in router.py): /api/v1

Endpoints
---------
GET /tasks/sorted          Sort all tasks using merge_sort or quick_sort.
GET /tasks/search          Search tasks using linear_search or binary_search.
GET /algorithms/benchmark  Benchmark all four algorithms against the live dataset.

All database I/O is handled via app.services (get_all_tasks).
All algorithm execution is handled via app.algorithms.
This module only handles HTTP concerns: routing, dependency injection,
query-parameter parsing, and response shaping.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import get_all_tasks
from app.algorithms import (
    merge_sort,
    quick_sort,
    get_key_function,
    linear_search,
    binary_search,
    run_all_benchmarks,
    BenchmarkResult,
)
from app.schemas import TaskResponse

# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

router = APIRouter(tags=["Algorithms"])


# ---------------------------------------------------------------------------
# Response schema for the benchmark endpoint
# ---------------------------------------------------------------------------

class BenchmarkResultResponse(BaseModel):
    """Single algorithm benchmark measurement."""

    algorithm: str = Field(description="Name of the algorithm measured")
    field: str = Field(description="Sort/search field used during measurement")
    dataset_size: int = Field(description="Number of tasks in the input list")
    elapsed_ms: float = Field(description="Wall-clock time in milliseconds (4 dp)")
    result_count: int = Field(description="Number of items produced by the algorithm")


class BenchmarkResponse(BaseModel):
    """Full benchmark report returned by GET /algorithms/benchmark."""

    sort_by: str = Field(description="Field used for the sorting benchmarks")
    search_query: str = Field(description="Query string used for the searching benchmarks")
    search_field: str = Field(description="Field searched during the searching benchmarks")
    results: list[BenchmarkResultResponse] = Field(
        description="One entry per algorithm (merge_sort, quick_sort, linear_search, binary_search)"
    )


# ---------------------------------------------------------------------------
# GET /tasks/sorted — return tasks sorted by a chosen field and algorithm
# ---------------------------------------------------------------------------

@router.get(
    "/tasks/sorted",
    response_model=list[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Get sorted tasks",
    description=(
        "Returns all tasks sorted by the specified field using either "
        "Merge Sort or Quick Sort. "
        "Supported sort fields: `title`, `priority`, `created_at`. "
        "Supported algorithms: `merge_sort` (default), `quick_sort`."
    ),
)
def get_sorted_tasks(
    sort_by: Literal["title", "priority", "created_at"] = Query(
        default="created_at",
        description="Field to sort tasks by",
    ),
    algorithm: Literal["merge_sort", "quick_sort"] = Query(
        default="merge_sort",
        description="Sorting algorithm to use",
    ),
    reverse: bool = Query(
        default=False,
        description="Set to true for descending order",
    ),
    db: Session = Depends(get_db),
) -> list[TaskResponse]:
    """
    Load all tasks from the database and return them sorted.

    The sort is performed in Python by the chosen algorithm so the
    algorithm's behaviour can be observed independently of the database
    query order.
    """
    tasks = get_all_tasks(db)

    try:
        key_fn = get_key_function(sort_by)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if algorithm == "merge_sort":
        sorted_tasks = merge_sort(tasks, key_fn, reverse=reverse)
    else:
        sorted_tasks = quick_sort(tasks, key_fn, reverse=reverse)

    return sorted_tasks  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# GET /tasks/search — search tasks by a chosen field and algorithm
# ---------------------------------------------------------------------------

@router.get(
    "/tasks/search",
    response_model=list[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Search tasks",
    description=(
        "Searches tasks by the specified field and query string using either "
        "Linear Search or Binary Search. "
        "Supported search fields: `title` (substring), `status` (exact), "
        "`priority` (exact). "
        "Supported algorithms: `linear_search` (default), `binary_search`. "
        "**Note:** Binary Search requires a sorted list and performs an exact "
        "match. For `title` substring matching on unsorted data use `linear_search`."
    ),
)
def search_tasks(
    query: str = Query(
        ...,
        min_length=1,
        description="Search term. Substring match for `title`, exact match for `status`/`priority`.",
    ),
    field: Literal["title", "status", "priority"] = Query(
        default="title",
        description="Task field to search against",
    ),
    algorithm: Literal["linear_search", "binary_search"] = Query(
        default="linear_search",
        description="Search algorithm to use",
    ),
    db: Session = Depends(get_db),
) -> list[TaskResponse]:
    """
    Load all tasks from the database and return those matching the query.

    Binary Search pre-sorts the task list by `field` using merge_sort
    before searching, so the caller does not need to guarantee ordering.
    """
    tasks = get_all_tasks(db)

    try:
        if algorithm == "linear_search":
            matched = linear_search(tasks, query, field)
        else:
            # binary_search requires the list to be sorted by the search field.
            # Sort fields that overlap with sorting key functions; fall back to
            # title for fields that only exist in the search domain.
            sort_field = field if field in ("title", "priority") else "title"
            try:
                key_fn = get_key_function(sort_field)
                sorted_tasks = merge_sort(tasks, key_fn)
            except ValueError:
                sorted_tasks = tasks  # type: ignore[assignment]
            matched = binary_search(sorted_tasks, query, field)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return matched  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# GET /algorithms/benchmark — run all algorithms and report timings
# ---------------------------------------------------------------------------

@router.get(
    "/algorithms/benchmark",
    response_model=BenchmarkResponse,
    status_code=status.HTTP_200_OK,
    summary="Benchmark all algorithms",
    description=(
        "Runs all four algorithms (merge_sort, quick_sort, linear_search, "
        "binary_search) against the current task dataset and returns timing "
        "data in milliseconds. "
        "Use `sort_by` to configure the field used for sorting benchmarks. "
        "Use `search_query` and `search_field` to configure the searching benchmarks. "
        "If `search_query` is empty, searching benchmarks will report 0 ms with 0 results."
    ),
)
def benchmark_algorithms(
    sort_by: Literal["title", "priority", "created_at"] = Query(
        default="title",
        description="Field used for sorting benchmarks (merge_sort, quick_sort)",
    ),
    search_query: str = Query(
        default="",
        description="Query string used for searching benchmarks (linear_search, binary_search)",
    ),
    search_field: Literal["title", "status", "priority"] = Query(
        default="title",
        description="Field used for searching benchmarks",
    ),
    db: Session = Depends(get_db),
) -> BenchmarkResponse:
    """
    Load all tasks from the database, run all four algorithms, and return
    structured timing results for each.
    """
    tasks = get_all_tasks(db)

    try:
        raw_results: list[BenchmarkResult] = run_all_benchmarks(
            tasks,
            sort_by=sort_by,
            search_query=search_query,
            search_field=search_field,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return BenchmarkResponse(
        sort_by=sort_by,
        search_query=search_query,
        search_field=search_field,
        results=[BenchmarkResultResponse(**r) for r in raw_results],
    )
