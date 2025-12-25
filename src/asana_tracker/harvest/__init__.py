"""Harvest API client package."""

from asana_tracker.harvest.client import HarvestClient
from asana_tracker.harvest.dependencies import HarvestClientDep, get_harvest_client
from asana_tracker.harvest.exceptions import (
    HarvestAPIError,
    HarvestAuthError,
    HarvestError,
    HarvestNotFoundError,
    HarvestRateLimitError,
    HarvestValidationError,
)
from asana_tracker.harvest.models import (
    CreateProject,
    CreateTimeEntry,
    CreateUser,
    Project,
    ProjectFilters,
    TimeEntry,
    TimeEntryFilters,
    UpdateProject,
    UpdateTimeEntry,
    UpdateUser,
    User,
    UserFilters,
)

__all__ = [
    # Client
    "HarvestClient",
    # Dependencies
    "HarvestClientDep",
    "get_harvest_client",
    # Exceptions
    "HarvestAPIError",
    "HarvestAuthError",
    "HarvestError",
    "HarvestNotFoundError",
    "HarvestRateLimitError",
    "HarvestValidationError",
    # Models - Projects
    "CreateProject",
    "Project",
    "ProjectFilters",
    "UpdateProject",
    # Models - Time Entries
    "CreateTimeEntry",
    "TimeEntry",
    "TimeEntryFilters",
    "UpdateTimeEntry",
    # Models - Users
    "CreateUser",
    "UpdateUser",
    "User",
    "UserFilters",
]
