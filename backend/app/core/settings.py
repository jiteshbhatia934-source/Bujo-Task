"""
Application settings — constants and non-environment configuration values.
Use this file for things that don't change per deployment but are not
hardcoded inline throughout the codebase.
"""

# ---------------------------------------------------------------------------
# Task priority settings
# ---------------------------------------------------------------------------
PRIORITY_VALUES = ["low", "medium", "high"]

PRIORITY_MAP: dict[str, int] = {
    "low": 1,
    "medium": 2,
    "high": 3,
}

# ---------------------------------------------------------------------------
# Task status settings
# ---------------------------------------------------------------------------
STATUS_VALUES = ["pending", "in_progress", "done"]
DEFAULT_STATUS = "pending"
DEFAULT_PRIORITY = "low"

# ---------------------------------------------------------------------------
# Algorithm settings
# ---------------------------------------------------------------------------
BENCHMARK_DATASET_SIZES: list[int] = [10, 500, 3000]

# ---------------------------------------------------------------------------
# API settings
# ---------------------------------------------------------------------------
API_V1_PREFIX = "/api/v1"
