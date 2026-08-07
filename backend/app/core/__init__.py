"""
Core package — centralises configuration and application settings.

Import from here throughout the application:
    from app.core import config
    from app.core import PRIORITY_MAP, API_V1_PREFIX
"""

from app.core.config import config
from app.core.settings import (
    PRIORITY_VALUES,
    PRIORITY_MAP,
    STATUS_VALUES,
    DEFAULT_STATUS,
    DEFAULT_PRIORITY,
    BENCHMARK_DATASET_SIZES,
    API_V1_PREFIX,
)

__all__ = [
    "config",
    "PRIORITY_VALUES",
    "PRIORITY_MAP",
    "STATUS_VALUES",
    "DEFAULT_STATUS",
    "DEFAULT_PRIORITY",
    "BENCHMARK_DATASET_SIZES",
    "API_V1_PREFIX",
]
