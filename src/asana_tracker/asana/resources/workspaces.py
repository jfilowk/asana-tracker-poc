"""Workspaces resource for Asana API."""

from typing import Any

from asana_tracker.asana.models.workspaces import Workspace, WorkspaceFilters
from asana_tracker.asana.resources.base import BaseResource


class WorkspacesResource(BaseResource):
    """Resource for managing Asana workspaces."""

    DEFAULT_OPT_FIELDS = ["name", "is_organization"]

    def get_all(self, filters: WorkspaceFilters | None = None) -> list[Workspace]:
        """Get all workspaces the user has access to.

        Args:
            filters: Optional filters for the query.

        Returns:
            List of workspaces.
        """
        api = self._transport.workspaces_api()
        opts = self._build_opts(filters)

        results: list[dict[str, Any]] = list(
            self._transport.call_iter(api.get_workspaces, opts)
        )
        return self._parse_list(results, Workspace)

    def get(self, workspace_gid: str) -> Workspace:
        """Get a specific workspace.

        Args:
            workspace_gid: The workspace GID.

        Returns:
            The workspace.
        """
        api = self._transport.workspaces_api()
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(
            api.get_workspace, workspace_gid, opts
        )
        return self._parse_response(result, Workspace)
