"""
Standalone Algorithm Verification Script for Masai Capstone Evaluation.
Verifies insertion_sort, merge_sort, quick_sort, linear_search, binary_search.
Prints explicit PASS / FAIL status for each test case.
"""

import sys
import os

# Robust path handling to ensure app package is always discoverable
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = current_dir if os.path.basename(current_dir) == "backend" else os.path.join(current_dir, "backend")

if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from types import SimpleNamespace

try:
    from app.algorithms import (
        insertion_sort,
        merge_sort,
        quick_sort,
        linear_search,
        binary_search,
        get_key_function,
    )
except ImportError:
    from backend.app.algorithms import (
        insertion_sort,
        merge_sort,
        quick_sort,
        linear_search,
        binary_search,
        get_key_function,
    )


def create_dummy_task(title, priority, status_val):
    return SimpleNamespace(
        id=1,
        title=title,
        priority=SimpleNamespace(value=priority),
        status=SimpleNamespace(value=status_val),
        created_at=None,
    )


def run_checks():
    print("==================================================")
    print("       BUJO ALGORITHM SPECIFICATION CHECKS        ")
    print("==================================================")

    tasks = [
        create_dummy_task("Write docs", "low", "todo"),
        create_dummy_task("Fix login bug", "high", "in_progress"),
        create_dummy_task("Deploy app", "medium", "done"),
        create_dummy_task("API authentication", "high", "todo"),
    ]

    title_key = get_key_function("title")
    priority_key = get_key_function("priority")

    passed_count = 0
    total_count = 5

    # 1. Check Insertion Sort
    sorted_insertion = [t.title for t in insertion_sort(tasks, title_key)]
    expected_title_sort = ["API authentication", "Deploy app", "Fix login bug", "Write docs"]
    if sorted_insertion == expected_title_sort:
        print("[PASS] 1. Insertion Sort (Title Ascending)")
        passed_count += 1
    else:
        print(f"[FAIL] 1. Insertion Sort (Got {sorted_insertion}, Expected {expected_title_sort})")

    # 2. Check Merge Sort
    sorted_merge = [t.title for t in merge_sort(tasks, priority_key)]
    expected_prio_sort = ["Write docs", "Deploy app", "Fix login bug", "API authentication"]
    if sorted_merge == expected_prio_sort:
        print("[PASS] 2. Merge Sort (Priority Ascending)")
        passed_count += 1
    else:
        print(f"[FAIL] 2. Merge Sort (Got {sorted_merge}, Expected {expected_prio_sort})")

    # 3. Check Quick Sort
    sorted_quick = [t.title for t in quick_sort(tasks, title_key, reverse=True)]
    expected_title_rev = ["Write docs", "Fix login bug", "Deploy app", "API authentication"]
    if sorted_quick == expected_title_rev:
        print("[PASS] 3. Quick Sort (Title Descending)")
        passed_count += 1
    else:
        print(f"[FAIL] 3. Quick Sort (Got {sorted_quick}, Expected {expected_title_rev})")

    # 4. Check Linear Search
    linear_res = [t.title for t in linear_search(tasks, "login", "title")]
    if linear_res == ["Fix login bug"]:
        print("[PASS] 4. Linear Search (Substring 'login')")
        passed_count += 1
    else:
        print(f"[FAIL] 4. Linear Search (Got {linear_res}, Expected ['Fix login bug'])")

    # 5. Check Binary Search
    sorted_for_bs = insertion_sort(tasks, title_key)
    binary_res = [t.title for t in binary_search(sorted_for_bs, "Deploy app", "title")]
    if binary_res == ["Deploy app"]:
        print("[PASS] 5. Binary Search (Exact match 'Deploy app')")
        passed_count += 1
    else:
        print(f"[FAIL] 5. Binary Search (Got {binary_res}, Expected ['Deploy app'])")

    print("==================================================")
    print(f"RESULT: {passed_count}/{total_count} CHECKS PASSED")
    print("==================================================")

    if passed_count != total_count:
        sys.exit(1)


if __name__ == "__main__":
    run_checks()
