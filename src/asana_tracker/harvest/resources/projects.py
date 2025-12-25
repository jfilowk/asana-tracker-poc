"""Projects resource for Harvest API."""

from asana_tracker.harvest.models.projects import (
    CreateProject,
    Project,
    ProjectFilters,
    UpdateProject,
)
from asana_tracker.harvest.resources.base import BaseResource


class ProjectsResource(BaseResource):
    """Resource for managing Harvest projects."""

    def get_all(self, filters: ProjectFilters | None = None) -> list[Project]:
        """Get all projects.

        Args:
            filters: Optional filters for the query.

        Returns:
            List of projects.
        """
        params = self._build_params(filters)
        return self._list("/projects", "projects", Project, params)

    def get(self, project_id: int) -> Project:
        """Get a specific project.

        Args:
            project_id: The project ID.

        Returns:
            The project.
        """
        return self._get(f"/projects/{project_id}", Project)

    def create(self, data: CreateProject) -> Project:
        """Create a new project.

        Args:
            data: The project data.

        Returns:
            The created project.
        """
        return self._create("/projects", data, Project)

    def update(self, project_id: int, data: UpdateProject) -> Project:
        """Update a project.

        Args:
            project_id: The project ID.
            data: The updated project data.

        Returns:
            The updated project.
        """
        return self._update(f"/projects/{project_id}", data, Project)

    def delete(self, project_id: int) -> None:
        """Delete a project.

        Note: This will also delete associated time entries and expenses.
        Invoices are retained.

        Args:
            project_id: The project ID.
        """
        self._delete(f"/projects/{project_id}")
