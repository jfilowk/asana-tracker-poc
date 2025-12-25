"""FastAPI dependencies for Asana client."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends

from asana_tracker.asana.client import AsanaClient
from asana_tracker.config import Settings, get_settings


def get_asana_client(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Generator[AsanaClient, None, None]:
    """Create an Asana client for dependency injection.

    Args:
        settings: Application settings.

    Yields:
        Configured Asana client.
    """
    client = AsanaClient(
        access_token=settings.asana_access_token.get_secret_value(),
    )
    try:
        yield client
    finally:
        client.close()


AsanaClientDep = Annotated[AsanaClient, Depends(get_asana_client)]
