"""
Database base — declarative base class shared by all SQLAlchemy models.

Every ORM model file should import Base from here and inherit from it:

    from app.database.base import Base

    class MyModel(Base):
        __tablename__ = "my_table"
        ...

Base.metadata holds all the table definitions, which allows
Base.metadata.create_all(bind=engine) in main.py to create every
table in a single call.
"""

from sqlalchemy.orm import declarative_base

# ---------------------------------------------------------------------------
# Shared declarative base
# ---------------------------------------------------------------------------

# All ORM models inherit from this Base.
# It tracks table metadata used by create_all / drop_all.
Base = declarative_base()
