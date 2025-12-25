"""Asana API client module."""

from asana_tracker.asana.client import AsanaClient
from asana_tracker.asana.dependencies import AsanaClientDep, get_asana_client
from asana_tracker.asana.exceptions import (
    AsanaAPIError,
    AsanaAuthError,
    AsanaError,
    AsanaForbiddenError,
    AsanaNotFoundError,
    AsanaRateLimitError,
    AsanaValidationError,
)
from asana_tracker.asana.models import (
    AsanaModel,
    CreateProject,
    CreateTask,
    Project,
    ProjectCompact,
    ProjectFilters,
    Task,
    TaskCompact,
    TaskFilters,
    TaskSearchFilters,
    UpdateProject,
    UpdateTask,
    User,
    UserCompact,
    UserFilters,
    Workspace,
    WorkspaceCompact,
    WorkspaceFilters,
)

__all__ = [
    # Client
    "AsanaClient",
    "AsanaClientDep",
    "get_asana_client",
    # Exceptions
    "AsanaError",
    "AsanaAPIError",
    "AsanaAuthError",
    "AsanaForbiddenError",
    "AsanaNotFoundError",
    "AsanaRateLimitError",
    "AsanaValidationError",
    # Models - Base
    "AsanaModel",
    # Models - Users
    "User",
    "UserCompact",
    "UserFilters",
    # Models - Tasks
    "Task",
    "TaskCompact",
    "TaskFilters",
    "TaskSearchFilters",
    "CreateTask",
    "UpdateTask",
    # Models - Projects
    "Project",
    "ProjectCompact",
    "ProjectFilters",
    "CreateProject",
    "UpdateProject",
    # Models - Workspaces
    "Workspace",
    "WorkspaceCompact",
    "WorkspaceFilters",
]
