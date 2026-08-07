"""
Bujo Task Management — FastAPI Application Entry Point
"""

from contextlib import asynccontextmanager
import time
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.core.config import config
import app.models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)
    app = FastAPI(
        title=config.APP_NAME,
        description="Task and project management API built with FastAPI and SQLAlchemy.",
        version=config.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # -------------------------------------------------------------------
    # Custom Middleware: Log HTTP method, path, and processing time in ms
    # -------------------------------------------------------------------
    @app.middleware("http")
    async def log_request_performance(request: Request, call_next):
        start_time = time.perf_counter()
        response = await call_next(request)
        process_time_ms = (time.perf_counter() - start_time) * 1000
        print(
            f"[{request.method}] {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Processing time: {process_time_ms:.2f}ms"
        )
        return response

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
        return {"message": f"Welcome to {config.APP_NAME} API"}

    @app.get("/health", tags=["Health"])
    def health():
        return {
            "status": "ok",
            "version": config.APP_VERSION,
            "environment": config.APP_ENV,
            "debug": config.DEBUG,
        }

    # -------------------------------------------------------------------
    # Routers — api_router aggregates /users, /projects, /tasks
    # -------------------------------------------------------------------
    from app.api import api_router  # noqa: PLC0415
    app.include_router(api_router, prefix="/api/v1")

    return app


app = create_app()
