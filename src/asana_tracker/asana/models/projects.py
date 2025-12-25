"""Project models for Asana API."""

from datetime import date, datetime

from pydantic import BaseModel

from asana_tracker.asana.models.base import AsanaModel
from asana_tracker.asana.models.workspaces import WorkspaceCompact


class ProjectCompact(AsanaModel):
    """Compact project reference."""

    name: str | None = None


class Project(AsanaModel):
    """Asana project."""

    name: str
    archived: bool | None = None
    color: str | None = None
    created_at: datetime | None = None
    current_status: dict[str, str] | None = None
    due_date: date | None = None
    due_on: date | None = None
    notes: str | None = None
    public: bool | None = None
    start_on: date | None = None
    workspace: WorkspaceCompact | None = None
    owner: dict[str, str] | None = None
    team: dict[str, str] | None = None


class ProjectFilters(BaseModel):
    """Filters for listing projects."""

    workspace: str | None = None
    team: str | None = None
    archived: bool | None = None
    opt_fields: list[str] | None = None


class CreateProject(BaseModel):
    """Request body for creating a project."""

    name: str
    workspace: str
    team: str | None = None
    archived: bool | None = None
    color: str | None = None
    due_on: date | None = None
    notes: str | None = None
    public: bool | None = None
    start_on: date | None = None


class UpdateProject(BaseModel):
    """Request body for updating a project."""

    name: str | None = None
    archived: bool | None = None
    color: str | None = None
    due_on: date | None = None
    notes: str | None = None
    public: bool | None = None
    start_on: date | None = None
