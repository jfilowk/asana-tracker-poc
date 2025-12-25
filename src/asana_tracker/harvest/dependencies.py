"""FastAPI dependencies for Harvest client."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends

from asana_tracker.config import Settings, get_settings
from asana_tracker.harvest.client import HarvestClient


def get_harvest_client(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Generator[HarvestClient, None, None]:
    """Create a Harvest client for dependency injection.

    Args:
        settings: Application settings.

    Yields:
        Configured Harvest client.
    """
    client = HarvestClient(
        access_token=settings.harvest_access_token.get_secret_value(),
        account_id=settings.harvest_account_id,
    )
    try:
        yield client
    finally:
        client.close()


HarvestClientDep = Annotated[HarvestClient, Depends(get_harvest_client)]
