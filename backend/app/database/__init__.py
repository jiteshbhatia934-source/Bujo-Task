"""
Database package — public interface.

Import from here throughout the application instead of referencing
individual submodules directly. This keeps imports short and allows
internal restructuring without touching every file that uses the DB layer.

Usage:
    from app.database import Base, engine, SessionLocal, get_db
"""

from app.database.base import Base
from app.database.database import engine
from app.database.session import SessionLocal, get_db

__all__ = [
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
]
