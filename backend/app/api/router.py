"""
API router — aggregates all resource routers under /api/v1.
"""

from fastapi import APIRouter

from app.api.user_routes import router as users_router
from app.api.project_routes import router as projects_router
from app.api.algorithm_routes import router as algorithm_router
from app.api.task_routes import router as tasks_router
from app.api.statistics_routes import router as statistics_router
from app.api.ai_routes import router as ai_router

api_router = APIRouter()

# ------------------------------------------------------------------
# Users & Projects
# ------------------------------------------------------------------

api_router.include_router(users_router)
api_router.include_router(projects_router)

# ------------------------------------------------------------------
# Algorithm Routes
# Register BEFORE task routes so /tasks/search and /tasks/sorted
# are matched before /tasks/{task_id}
# ------------------------------------------------------------------

api_router.include_router(algorithm_router)

# ------------------------------------------------------------------
# Task CRUD Routes
# ------------------------------------------------------------------

api_router.include_router(tasks_router)

# ------------------------------------------------------------------
# Statistics
# ------------------------------------------------------------------

api_router.include_router(statistics_router)

# ------------------------------------------------------------------
# AI Quick Add
# ------------------------------------------------------------------

api_router.include_router(ai_router)