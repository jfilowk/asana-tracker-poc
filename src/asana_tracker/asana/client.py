"""Asana API client."""

from __future__ import annotations

from typing import TYPE_CHECKING

from asana_tracker.asana.resources.projects import ProjectsResource
from asana_tracker.asana.resources.tasks import TasksResource
from asana_tracker.asana.resources.users import UsersResource
from asana_tracker.asana.resources.workspaces import WorkspacesResource
from asana_tracker.asana.transport import AsanaTransport

if TYPE_CHECKING:
    from types import TracebackType


class AsanaClient:
    """Asana API client with resource-based interface.

    Example:
        ```python
        with AsanaClient(access_token) as client:
            me = client.users.me()
            tasks = client.tasks.get_all(TaskFilters(
                assignee="me",
                workspace=me.workspaces[0].gid,
            ))
            for task in tasks:
                print(task.name)
        ```
    """

    def __init__(self, access_token: str) -> None:
        """Initialize the Asana client.

        Args:
            access_token: Asana API access token (Personal Access Token or OAuth).
        """
        self._transport = AsanaTransport(access_token)

        # Resource accessors
        self.users = UsersResource(self._transport)
        self.tasks = TasksResource(self._transport)
        self.projects = ProjectsResource(self._transport)
        self.workspaces = WorkspacesResource(self._transport)

    def close(self) -> None:
        """Close the client."""
        self._transport.close()

    def __enter__(self) -> AsanaClient:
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
