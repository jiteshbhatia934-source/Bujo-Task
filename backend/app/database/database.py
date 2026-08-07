"""
Database engine — creates and configures the SQLAlchemy engine.

This module is the single source of truth for the database engine.
All other modules (session, base) import `engine` from here.

The DATABASE_URL is loaded from the .env file via core/config.py.
If not set, it defaults to SQLite at ./bujo.db for local development.
"""

from sqlalchemy import create_engine

from app.core.config import config

# ---------------------------------------------------------------------------
# Engine configuration
# ---------------------------------------------------------------------------

# Build engine kwargs conditionally so they work for both SQLite and
# PostgreSQL (or other databases) without manual changes.
_engine_kwargs: dict = {
    # Echo SQL statements to stdout — useful during development, disable in prod
    "echo": config.DEBUG,
}

# SQLite requires check_same_thread=False when used with FastAPI/threading
if "sqlite" in config.DATABASE_URL:
    _engine_kwargs["connect_args"] = {"check_same_thread": False}

# The main engine instance — shared across the entire application
engine = create_engine(config.DATABASE_URL, **_engine_kwargs)
