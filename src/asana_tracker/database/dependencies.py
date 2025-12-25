"""FastAPI dependencies for database session."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from asana_tracker.database.engine import get_engine


def get_db_session() -> Generator[Session, None, None]:
    """Create a database session for dependency injection.

    Yields:
        Database session that auto-closes on exit.
    """
    engine = get_engine()
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db_session)]
