"""
Bujo Task Management — FastAPI Application Entry Point

Startup sequence:
  1. Load environment variables from .env via python-dotenv
  2. Create a FastAPI app with lifespan context
  3. On startup, call Base.metadata.create_all(bind=engine) to ensure
     all SQLAlchemy tables exist in the database (no-op if they already do).
  4. Register middleware, health routes, and future API routers.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ---------------------------------------------------------------------------
# Database initialisation — import engine and Base to create tables on startup
# ---------------------------------------------------------------------------
from app.database import Base, engine   # noqa: E402  (after load_dotenv in config)
from app.core.config import config       # loads .env automatically

# ---------------------------------------------------------------------------
# Model registration — MUST be imported before Base.metadata.create_all()
# so that SQLAlchemy knows about all table definitions.
# ---------------------------------------------------------------------------
import app.models  # noqa: F401  (side-effect import — registers User, Project, Task)


# ---------------------------------------------------------------------------
# Lifespan — runs once on startup and once on shutdown
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan handler (FastAPI's modern replacement for @on_event).

    Startup:
        - Create all database tables defined via SQLAlchemy models.
          Even though no models exist yet, this is safe — it is a no-op
          until models are added in later phases.

    Shutdown:
        - Any clean-up (e.g. closing connection pools) can be added here.
    """
    # --- Startup ---
    # Create tables for every model that has imported Base and been loaded.
    # In production, replace this with Alembic migrations.
    Base.metadata.create_all(bind=engine)

    yield  # Application runs here

    # --- Shutdown ---
    # Nothing to clean up yet; add engine.dispose() if switching to PostgreSQL.


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""

    app = FastAPI(
        title=config.APP_NAME,
        description=(
            "A task and project management API built with FastAPI and SQLAlchemy. "
            "Supports projects, tasks, custom algorithms, and AI-powered quick-add."
        ),
        version=config.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,   # attach the startup/shutdown handler
    )

    # -------------------------------------------------------------------
    # CORS Middleware (Explicit origins & methods per Masai Spec)
    # -------------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "Accept"],
    )
    # -------------------------------------------------------------------
    # Root / health endpoints
    # -------------------------------------------------------------------

    @app.get("/", tags=["Health"])
    def root():
        """Health check — confirms the API is running."""
        return {"message": f"Welcome to {config.APP_NAME} API"}

    @app.get("/health", tags=["Health"])
    def health():
        """Detailed health check."""
        return {
            "status": "ok",
            "version": config.APP_VERSION,
            "environment": config.APP_ENV,
            "debug": config.DEBUG,
        }

    # -------------------------------------------------------------------
    # Routers — api_router aggregates /users, /projects, /tasks
    # -------------------------------------------------------------------
    from app.api import api_router  # noqa: PLC0415 (intentional deferred import)
    app.include_router(api_router, prefix="/api/v1")

    return app


# ---------------------------------------------------------------------------
# Application instance (used by Uvicorn: uvicorn app.main:app --reload)
# ---------------------------------------------------------------------------
app = create_app()
