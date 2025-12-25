from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import date

from fastapi import FastAPI, Query
from pydantic import BaseModel

from asana_tracker.asana import AsanaClientDep, TaskFilters
from asana_tracker.asana import Task as AsanaTask
from asana_tracker.config import get_settings
from asana_tracker.users import router as users_router


class MessageResponse(BaseModel):
    """Response model for message endpoints."""

    message: str


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str


class ProjectInfo(BaseModel):
    """Project information."""

    gid: str
    name: str


class TaskResponse(BaseModel):
    """Task model for API response."""

    gid: str
    name: str
    completed: bool
    due_on: str | None = None
    projects: list[ProjectInfo] = []


class TasksResponse(BaseModel):
    """Response model for tasks endpoint."""

    tasks: list[TaskResponse]
    count: int


settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler.

    Database tables are managed by Alembic migrations.
    Run `uv run alembic upgrade head` to apply migrations.
    """
    # Tables are created by Alembic migrations, not here
    yield


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)

# Include routers
app.include_router(users_router)


@app.get("/")
async def root() -> MessageResponse:
    """Root endpoint."""
    return MessageResponse(message="Welcome to Asana Tracker")


@app.get("/health")
async def health() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse(status="healthy")


def _filter_tasks(
    tasks: list[AsanaTask],
    completed: bool | None = None,
    due_before: date | None = None,
    due_after: date | None = None,
    project: str | None = None,
) -> list[AsanaTask]:
    """Apply local filters to tasks.

    The Asana API doesn't support all filter combinations directly,
    so we apply some filters on the client side.
    """
    result = tasks

    # Filter by completion status
    if completed is not None:
        result = [t for t in result if t.completed == completed]

    # Filter by due date (before)
    if due_before is not None:
        result = [t for t in result if t.due_on is not None and t.due_on <= due_before]

    # Filter by due date (after)
    if due_after is not None:
        result = [t for t in result if t.due_on is not None and t.due_on >= due_after]

    # Filter by project (matches name or gid)
    if project is not None:
        project_lower = project.lower()
        result = [
            t
            for t in result
            if any(
                (p.name and project_lower in p.name.lower()) or p.gid == project
                for p in t.projects
            )
        ]

    return result


@app.get("/tasks")
async def get_tasks(
    client: AsanaClientDep,
    completed: bool | None = Query(None, description="Filter by completion status"),
    due_before: date | None = Query(
        None, description="Filter tasks due before this date"
    ),
    due_after: date | None = Query(
        None, description="Filter tasks due after this date"
    ),
    project: str | None = Query(None, description="Filter by project name or GID"),
) -> TasksResponse:
    """Get all tasks assigned to the current user with optional filters."""
    # Get current user and their workspaces
    me = client.users.me()

    # Fetch tasks from all workspaces
    all_tasks: list[AsanaTask] = []
    for workspace in me.workspaces:
        filters = TaskFilters(assignee="me", workspace=workspace.gid)
        tasks = client.tasks.get_all(filters)
        all_tasks.extend(tasks)

    # Apply local filters
    filtered_tasks = _filter_tasks(
        all_tasks,
        completed=completed,
        due_before=due_before,
        due_after=due_after,
        project=project,
    )

    # Convert to response model
    response_tasks = [
        TaskResponse(
            gid=task.gid,
            name=task.name,
            completed=task.completed,
            due_on=task.due_on.isoformat() if task.due_on else None,
            projects=[ProjectInfo(gid=p.gid, name=p.name or "") for p in task.projects],
        )
        for task in filtered_tasks
    ]

    return TasksResponse(tasks=response_tasks, count=len(response_tasks))
