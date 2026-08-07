"""
API package — public interface for the api sub-package.

Exposes the top-level api_router so that app.main can import it with
a single clean import:

    from app.api import api_router

The api_router aggregates all resource routers (users, projects, tasks)
under /api/v1.
"""

from app.api.router import api_router  # noqa: F401

__all__ = ["api_router"]
