"""Workspace models for Asana API."""

from pydantic import BaseModel

from asana_tracker.asana.models.base import AsanaModel


class Workspace(AsanaModel):
    """Asana workspace."""

    name: str
    is_organization: bool | None = None


class WorkspaceCompact(AsanaModel):
    """Compact workspace reference."""

    name: str | None = None


class WorkspaceFilters(BaseModel):
    """Filters for listing workspaces."""

    # Workspaces API doesn't have many filter options
    opt_fields: list[str] | None = None
