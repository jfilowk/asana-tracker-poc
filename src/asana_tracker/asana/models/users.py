"""User models for Asana API."""

from pydantic import BaseModel

from asana_tracker.asana.models.base import AsanaModel
from asana_tracker.asana.models.workspaces import WorkspaceCompact


class User(AsanaModel):
    """Asana user."""

    name: str
    email: str | None = None
    photo: dict[str, str] | None = None
    workspaces: list[WorkspaceCompact] = []


class UserCompact(AsanaModel):
    """Compact user reference."""

    name: str | None = None


class UserFilters(BaseModel):
    """Filters for listing users."""

    workspace: str | None = None
    team: str | None = None
    opt_fields: list[str] | None = None
