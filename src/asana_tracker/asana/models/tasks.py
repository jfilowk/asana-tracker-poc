"""Task models for Asana API."""

from datetime import date, datetime

from pydantic import BaseModel

from asana_tracker.asana.models.base import AsanaModel
from asana_tracker.asana.models.projects import ProjectCompact
from asana_tracker.asana.models.users import UserCompact
from asana_tracker.asana.models.workspaces import WorkspaceCompact


class TaskCompact(AsanaModel):
    """Compact task reference."""

    name: str | None = None


class Task(AsanaModel):
    """Asana task."""

    name: str
    completed: bool
    completed_at: datetime | None = None
    created_at: datetime | None = None
    due_on: date | None = None
    due_at: datetime | None = None
    assignee: UserCompact | None = None
    notes: str | None = None
    projects: list[ProjectCompact] = []
    workspace: WorkspaceCompact | None = None
    parent: TaskCompact | None = None
    start_on: date | None = None
    start_at: datetime | None = None
    tags: list[dict[str, str]] = []


class TaskFilters(BaseModel):
    """Filters for querying tasks.

    Note: Either (assignee + workspace), project, or tag is required.
    """

    assignee: str | None = None
    workspace: str | None = None
    project: str | None = None
    section: str | None = None
    completed_since: datetime | None = None
    modified_since: datetime | None = None
    opt_fields: list[str] | None = None


class TaskSearchFilters(BaseModel):
    """Filters for searching tasks in a workspace.

    Note: Requires premium Asana.
    """

    text: str | None = None
    completed: bool | None = None
    is_subtask: bool | None = None
    has_attachment: bool | None = None
    is_blocked: bool | None = None
    is_blocking: bool | None = None
    assignee_any: str | None = None
    projects_any: str | None = None
    tags_any: str | None = None
    due_on_before: date | None = None
    due_on_after: date | None = None
    start_on_before: date | None = None
    start_on_after: date | None = None
    created_on_before: date | None = None
    created_on_after: date | None = None
    completed_on_before: date | None = None
    completed_on_after: date | None = None
    modified_on_before: date | None = None
    modified_on_after: date | None = None
    sort_by: str | None = None
    sort_ascending: bool | None = None
    opt_fields: list[str] | None = None


class CreateTask(BaseModel):
    """Request body for creating a task."""

    name: str
    workspace: str | None = None
    projects: list[str] | None = None
    assignee: str | None = None
    notes: str | None = None
    due_on: date | None = None
    due_at: datetime | None = None
    start_on: date | None = None
    start_at: datetime | None = None
    parent: str | None = None
    tags: list[str] | None = None


class UpdateTask(BaseModel):
    """Request body for updating a task."""

    name: str | None = None
    completed: bool | None = None
    assignee: str | None = None
    notes: str | None = None
    due_on: date | None = None
    due_at: datetime | None = None
    start_on: date | None = None
    start_at: datetime | None = None
