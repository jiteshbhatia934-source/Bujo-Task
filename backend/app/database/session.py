"""
Database session — session factory and get_db() dependency.

SessionLocal is the factory used to create individual database sessions.
get_db() is a FastAPI dependency that yields a session per request and
guarantees it is closed when the request finishes (even on errors).

Usage in a route handler:
    from fastapi import Depends
    from sqlalchemy.orm import Session
    from app.database.session import get_db

    @router.get("/items")
    def list_items(db: Session = Depends(get_db)):
        return db.query(Item).all()
"""

from typing import Generator

from sqlalchemy.orm import sessionmaker, Session

# Import engine from the dedicated engine module — keeps concerns separate
from app.database.database import engine

# ---------------------------------------------------------------------------
# Session factory
# ---------------------------------------------------------------------------

# autocommit=False — changes are not written to the DB until db.commit() is called
# autoflush=False  — prevents automatic flushing before queries (gives explicit control)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# ---------------------------------------------------------------------------
# FastAPI dependency — yields one session per request
# ---------------------------------------------------------------------------

def get_db() -> Generator[Session, None, None]:
    """
    Dependency that provides a database session for a single request.

    Opens a session before the route handler runs, yields it for use,
    and closes it in the finally block — regardless of success or failure.

    Inject with:
        db: Session = Depends(get_db)
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
