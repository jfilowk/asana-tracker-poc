"""Projects resource for Asana API."""

from typing import Any

from asana_tracker.asana.models.projects import (
    CreateProject,
    Project,
    ProjectFilters,
    UpdateProject,
)
from asana_tracker.asana.resources.base import BaseResource


class ProjectsResource(BaseResource):
    """Resource for managing Asana projects."""

    DEFAULT_OPT_FIELDS = [
        "name",
        "archived",
        "color",
        "created_at",
        "due_date",
        "due_on",
        "notes",
        "public",
        "start_on",
        "workspace",
        "workspace.name",
        "owner",
        "team",
    ]

    def get_all(self, filters: ProjectFilters | None = None) -> list[Project]:
        """Get all projects.

        Args:
            filters: Optional filters for the query.

        Returns:
            List of projects.
        """
        api = self._transport.projects_api()
        opts = self._build_opts(filters)

        # Use workspace or team specific endpoint if filter provided
        results: list[dict[str, Any]]
        if filters and filters.workspace:
            workspace_gid = opts.pop("workspace")
            results = list(
                self._transport.call_iter(
                    api.get_projects_for_workspace, workspace_gid, opts
                )
            )
        elif filters and filters.team:
            team_gid = opts.pop("team")
            results = list(
                self._transport.call_iter(api.get_projects_for_team, team_gid, opts)
            )
        else:
            results = list(self._transport.call_iter(api.get_projects, opts))

        return self._parse_list(results, Project)

    def get(self, project_gid: str) -> Project:
        """Get a specific project.

        Args:
            project_gid: The project GID.

        Returns:
            The project.
        """
        api = self._transport.projects_api()
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(
            api.get_project, project_gid, opts
        )
        return self._parse_response(result, Project)

    def create(self, data: CreateProject) -> Project:
        """Create a new project.

        Args:
            data: The project data.

        Returns:
            The created project.
        """
        api = self._transport.projects_api()
        body = {"data": data.model_dump(exclude_none=True)}
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(api.create_project, body, opts)
        return self._parse_response(result, Project)

    def update(self, project_gid: str, data: UpdateProject) -> Project:
        """Update a project.

        Args:
            project_gid: The project GID.
            data: The updated project data.

        Returns:
            The updated project.
        """
        api = self._transport.projects_api()
        body = {"data": data.model_dump(exclude_none=True)}
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(
            api.update_project, project_gid, body, opts
        )
        return self._parse_response(result, Project)

    def delete(self, project_gid: str) -> None:
        """Delete a project.

        Args:
            project_gid: The project GID.
        """
        api = self._transport.projects_api()
        self._transport.call(api.delete_project, project_gid)
