"""
Algorithm routes — sorting, searching, and benchmarking endpoints for tasks.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import get_all_tasks
from app.algorithms import (
    insertion_sort,
    merge_sort,
    quick_sort,
    get_key_function,
    linear_search,
    binary_search,
    run_all_benchmarks,
    BenchmarkResult,
)
from app.schemas import TaskResponse

router = APIRouter(tags=["Algorithms"])


class BenchmarkResultResponse(BaseModel):
    algorithm: str = Field(description="Name of the algorithm measured")
    field: str = Field(description="Sort/search field used during measurement")
    dataset_size: int = Field(description="Number of tasks in the input list")
    elapsed_ms: float = Field(description="Wall-clock time in milliseconds (4 dp)")
    comparison_count: int = Field(description="Number of comparisons performed")
    result_count: int = Field(description="Number of items produced by the algorithm")


class BenchmarkResponse(BaseModel):
    sort_by: str = Field(description="Field used for the sorting benchmarks")
    search_query: str = Field(description="Query string used for the searching benchmarks")
    search_field: str = Field(description="Field searched during the searching benchmarks")
    results: list[BenchmarkResultResponse] = Field(
        description="Benchmark measurements for insertion_sort, merge_sort, quick_sort, linear_search, binary_search"
    )


@router.get(
    "/tasks/sorted",
    response_model=list[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Get sorted tasks",
)
def get_sorted_tasks(
    sort_by: Literal["title", "priority", "created_at"] = Query(
        default="created_at",
        description="Field to sort tasks by",
    ),
    algorithm: Literal["insertion_sort", "merge_sort", "quick_sort"] = Query(
        default="insertion_sort",
        description="Sorting algorithm to use",
    ),
    reverse: bool = Query(
        default=False,
        description="Set to true for descending order",
    ),
    db: Session = Depends(get_db),
) -> list[TaskResponse]:
    tasks = get_all_tasks(db)

    try:
        key_fn = get_key_function(sort_by)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if algorithm == "insertion_sort":
        sorted_tasks = insertion_sort(tasks, key_fn, reverse=reverse)
    elif algorithm == "merge_sort":
        sorted_tasks = merge_sort(tasks, key_fn, reverse=reverse)
    else:
        sorted_tasks = quick_sort(tasks, key_fn, reverse=reverse)

    return sorted_tasks  # type: ignore[return-value]


@router.get(
    "/tasks/search",
    response_model=list[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Search tasks",
)
def search_tasks(
    query: str = Query(
        ...,
        min_length=1,
        description="Search term",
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
    tasks = get_all_tasks(db)

    if not tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No task matching '{query}' found.",
        )

    try:
        if algorithm == "linear_search":
            res = linear_search(tasks, query, field)
        else:
            sort_field = field if field in ("title", "priority") else "title"
            try:
                key_fn = get_key_function(sort_field)
                sorted_tasks = insertion_sort(tasks, key_fn)
            except ValueError:
                sorted_tasks = tasks
            res = binary_search(sorted_tasks, query, field)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if isinstance(res, int):
        if res == -1:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No task matching '{query}' found.",
            )
        target_list = sorted_tasks if algorithm == "binary_search" else tasks
        return [target_list[res]]  # type: ignore[return-value]
    elif isinstance(res, list):
        if not res:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No task matching '{query}' found.",
            )
        return res  # type: ignore[return-value]
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No task matching '{query}' found.",
    )


@router.get(
    "/algorithms/benchmark",
    response_model=BenchmarkResponse,
    status_code=status.HTTP_200_OK,
    summary="Benchmark all algorithms",
)
def benchmark_algorithms(
    sort_by: Literal["title", "priority", "created_at"] = Query(
        default="title",
    ),
    search_query: str = Query(
        default="",
    ),
    search_field: Literal["title", "status", "priority"] = Query(
        default="title",
    ),
    db: Session = Depends(get_db),
) -> BenchmarkResponse:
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
