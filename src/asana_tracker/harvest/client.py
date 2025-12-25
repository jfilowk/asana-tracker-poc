"""Harvest API client."""

from __future__ import annotations

from typing import TYPE_CHECKING

from asana_tracker.harvest.resources.projects import ProjectsResource
from asana_tracker.harvest.resources.time_entries import TimeEntriesResource
from asana_tracker.harvest.resources.users import UsersResource
from asana_tracker.harvest.transport import HarvestTransport

if TYPE_CHECKING:
    from types import TracebackType


class HarvestClient:
    """Harvest API client with resource-based interface.

    Example:
        ```python
        with HarvestClient(token, account_id) as client:
            me = client.users.me()
            entries = client.time_entries.get_all(TimeEntryFilters(is_running=True))
            client.time_entries.stop(entries[0].id)
        ```
    """

    def __init__(
        self,
        access_token: str,
        account_id: str,
        timeout: float = 30.0,
    ) -> None:
        """Initialize the Harvest client.

        Args:
            access_token: Harvest API access token.
            account_id: Harvest account ID.
            timeout: Request timeout in seconds.
        """
        self._transport = HarvestTransport(access_token, account_id, timeout)

        # Resource accessors
        self.time_entries = TimeEntriesResource(self._transport)
        self.projects = ProjectsResource(self._transport)
        self.users = UsersResource(self._transport)

    def close(self) -> None:
        """Close the HTTP client."""
        self._transport.close()

    def __enter__(self) -> HarvestClient:
        """Enter context manager."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit context manager."""
        self.close()
