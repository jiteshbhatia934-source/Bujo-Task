"""
Standalone Algorithm Verification Script for Masai Capstone Evaluation (Section 2 Task 7).
Implements exact 7 test cases from Section 2 Task 7 specification.
Prints PASS/FAIL for every case using plain if/else statements.
"""

import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = current_dir if os.path.basename(current_dir) == "backend" else os.path.join(current_dir, "backend")

if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    # pyrefly: ignore [missing-import]
    from app.algorithms import (
        insertion_sort,
        insertion_sort_count,
        binary_search,
        binary_search_count,
        linear_search,
        linear_search_count,
    )
except ImportError:
    from backend.app.algorithms import (
        insertion_sort,
        insertion_sort_count,
        binary_search,
        binary_search_count,
        linear_search,
        linear_search_count,
    )


def run_checks():
    passed = 0
    total = 7

    # Case 1: insertion_sort on an empty list leaves it empty
    empty_list = []
    res1 = insertion_sort(empty_list, key="val")
    if res1 == [] and empty_list == []:
        print("PASS: insertion_sort_empty_list")
        passed += 1
    else:
        print(f"FAIL: insertion_sort_empty_list — expected [], got {res1}")

    # Case 2: insertion_sort on a single-element list leaves that element unchanged
    single = [{"val": 42}]
    res2 = insertion_sort(single, key="val")
    if res2 == [{"val": 42}]:
        print("PASS: insertion_sort_single_element")
        passed += 1
    else:
        print(f"FAIL: insertion_sort_single_element — expected [{'{val: 42}'}], got {res2}")

    # Case 3: binary_search finds first, last, and middle index in sorted list
    sorted_list = [{"val": "apple"}, {"val": "banana"}, {"val": "cherry"}]
    idx_first = binary_search(sorted_list, "apple", key="val")
    idx_mid = binary_search(sorted_list, "banana", key="val")
    idx_last = binary_search(sorted_list, "cherry", key="val")
    if idx_first == 0 and idx_mid == 1 and idx_last == 2:
        print("PASS: binary_search_first_mid_last")
        passed += 1
    else:
        print(f"FAIL: binary_search_first_mid_last — expected (0, 1, 2), got ({idx_first}, {idx_mid}, {idx_last})")

    # Case 4: binary_search returns not-found (-1) when target absent
    idx_absent = binary_search(sorted_list, "dragonfruit", key="val")
    if idx_absent == -1:
        print("PASS: binary_search_absent_value")
        passed += 1
    else:
        print(f"FAIL: binary_search_absent_value — expected -1, got {idx_absent}")

    # Case 5: insertion_sort_count returns int > 0 and leaves list sorted
    small_list = [{"val": 30}, {"val": 10}, {"val": 20}]
    cnt5 = insertion_sort_count(small_list, key="val")
    if small_list == [{"val": 10}, {"val": 20}, {"val": 30}] and type(cnt5) is int and cnt5 > 0:
        print("PASS: insertion_sort_count_returns_int")
        passed += 1
    else:
        print(f"FAIL: insertion_sort_count_returns_int — got count {cnt5}, list {small_list}")

    # Case 6: binary_search_count returns dict {"index": expected_idx, "comparison_count": int > 0}
    dict_sorted = [{"val": "a"}, {"val": "b"}, {"val": "c"}]
    res6 = binary_search_count(dict_sorted, "b", key="val")
    if res6.get("index") == 1 and type(res6.get("comparison_count")) is int and res6["comparison_count"] > 0:
        print("PASS: binary_search_count_dict")
        passed += 1
    else:
        print(f"FAIL: binary_search_count_dict — expected index 1 with count > 0, got {res6}")

    # Case 7: linear_search_count for absent value returns {"index": -1, "comparison_count": len(list)}
    items7 = [{"val": "x"}, {"val": "y"}, {"val": "z"}]
    res7 = linear_search_count(items7, "w", key="val")
    if res7.get("index") == -1 and res7.get("comparison_count") == len(items7):
        print("PASS: linear_search_count_absent")
        passed += 1
    else:
        print(f"FAIL: linear_search_count_absent — expected index -1, count {len(items7)}, got {res7}")

    print("--------------------------------------------------")
    print(f"SUMMARY: {passed}/{total} CASES PASSED")

    if passed != total:
        sys.exit(1)


if __name__ == "__main__":
    run_checks()
