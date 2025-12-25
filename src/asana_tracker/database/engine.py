"""Database engine and session configuration."""

from functools import lru_cache

from sqlalchemy import Engine
from sqlmodel import SQLModel, create_engine

from asana_tracker.config import get_settings


@lru_cache
def get_engine() -> Engine:
    """Get cached database engine.

    Returns:
        SQLAlchemy engine configured from settings.
    """
    settings = get_settings()
    database_url = settings.database_url

    # SQLite requires check_same_thread=False for FastAPI
    connect_args: dict[str, bool] = {}
    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False

    return create_engine(database_url, connect_args=connect_args)


def create_db_and_tables() -> None:
    """Create all tables in the database."""
    engine = get_engine()
    SQLModel.metadata.create_all(engine)
