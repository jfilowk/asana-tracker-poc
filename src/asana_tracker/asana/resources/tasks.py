"""Tasks resource for Asana API."""

from typing import Any

from asana_tracker.asana.models.tasks import (
    CreateTask,
    Task,
    TaskFilters,
    TaskSearchFilters,
    UpdateTask,
)
from asana_tracker.asana.resources.base import BaseResource


class TasksResource(BaseResource):
    """Resource for managing Asana tasks."""

    DEFAULT_OPT_FIELDS = [
        "name",
        "completed",
        "completed_at",
        "created_at",
        "due_on",
        "due_at",
        "assignee",
        "assignee.name",
        "notes",
        "projects",
        "projects.name",
        "workspace",
        "workspace.name",
        "parent",
        "parent.name",
        "start_on",
        "start_at",
        "tags",
        "tags.name",
    ]

    def get_all(self, filters: TaskFilters) -> list[Task]:
        """Get all tasks.

        Note: Requires either (assignee + workspace), project, or section filter.

        Args:
            filters: Filters for the query.

        Returns:
            List of tasks.
        """
        api = self._transport.tasks_api()
        opts = self._build_opts(filters)

        # Use section or project specific endpoint if available
        results: list[dict[str, Any]]
        if filters.section:
            section_gid = opts.pop("section")
            results = list(
                self._transport.call_iter(api.get_tasks_for_section, section_gid, opts)
            )
        elif filters.project:
            project_gid = opts.pop("project")
            results = list(
                self._transport.call_iter(api.get_tasks_for_project, project_gid, opts)
            )
        else:
            results = list(self._transport.call_iter(api.get_tasks, opts))

        return self._parse_list(results, Task)

    def search(
        self, workspace_gid: str, filters: TaskSearchFilters | None = None
    ) -> list[Task]:
        """Search tasks in a workspace.

        Note: Requires premium Asana subscription.

        Args:
            workspace_gid: The workspace GID to search in.
            filters: Search filters.

        Returns:
            List of matching tasks.
        """
        api = self._transport.tasks_api()
        opts = self._build_opts(filters)

        # Convert filter field names to API parameter names
        field_mapping = {
            "assignee_any": "assignee.any",
            "projects_any": "projects.any",
            "tags_any": "tags.any",
            "due_on_before": "due_on.before",
            "due_on_after": "due_on.after",
            "start_on_before": "start_on.before",
            "start_on_after": "start_on.after",
            "created_on_before": "created_on.before",
            "created_on_after": "created_on.after",
            "completed_on_before": "completed_on.before",
            "completed_on_after": "completed_on.after",
            "modified_on_before": "modified_on.before",
            "modified_on_after": "modified_on.after",
        }

        for old_key, new_key in field_mapping.items():
            if old_key in opts:
                opts[new_key] = opts.pop(old_key)

        results: list[dict[str, Any]] = list(
            self._transport.call_iter(
                api.search_tasks_for_workspace, workspace_gid, opts
            )
        )
        return self._parse_list(results, Task)

    def get(self, task_gid: str) -> Task:
        """Get a specific task.

        Args:
            task_gid: The task GID.

        Returns:
            The task.
        """
        api = self._transport.tasks_api()
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(api.get_task, task_gid, opts)
        return self._parse_response(result, Task)

    def create(self, data: CreateTask) -> Task:
        """Create a new task.

        Args:
            data: The task data.

        Returns:
            The created task.
        """
        api = self._transport.tasks_api()
        body = {"data": data.model_dump(exclude_none=True)}
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(api.create_task, body, opts)
        return self._parse_response(result, Task)

    def update(self, task_gid: str, data: UpdateTask) -> Task:
        """Update a task.

        Args:
            task_gid: The task GID.
            data: The updated task data.

        Returns:
            The updated task.
        """
        api = self._transport.tasks_api()
        body = {"data": data.model_dump(exclude_none=True)}
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(
            api.update_task, task_gid, body, opts
        )
        return self._parse_response(result, Task)

    def delete(self, task_gid: str) -> None:
        """Delete a task.

        Args:
            task_gid: The task GID.
        """
        api = self._transport.tasks_api()
        self._transport.call(api.delete_task, task_gid)

    def complete(self, task_gid: str) -> Task:
        """Mark a task as completed.

        Args:
            task_gid: The task GID.

        Returns:
            The updated task.
        """
        return self.update(task_gid, UpdateTask(completed=True))

    def uncomplete(self, task_gid: str) -> Task:
        """Mark a task as not completed.

        Args:
            task_gid: The task GID.

        Returns:
            The updated task.
        """
        return self.update(task_gid, UpdateTask(completed=False))

    def get_subtasks(self, task_gid: str) -> list[Task]:
        """Get subtasks of a task.

        Args:
            task_gid: The parent task GID.

        Returns:
            List of subtasks.
        """
        api = self._transport.tasks_api()
        opts = self._build_opts()

        results: list[dict[str, Any]] = list(
            self._transport.call_iter(api.get_subtasks_for_task, task_gid, opts)
        )
        return self._parse_list(results, Task)
