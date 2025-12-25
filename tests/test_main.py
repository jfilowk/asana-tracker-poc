"""Tests for the main FastAPI application."""

from datetime import date
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from asana_tracker.asana import Task
from asana_tracker.asana.models.projects import ProjectCompact
from asana_tracker.asana.models.workspaces import WorkspaceCompact
from asana_tracker.main import app

client = TestClient(app)


def test_root() -> None:
    """Test root endpoint returns welcome message."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Asana Tracker"}


def test_health() -> None:
    """Test health endpoint returns healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def _create_mock_task(
    gid: str,
    name: str,
    completed: bool,
    due_on: date | None = None,
    projects: list[tuple[str, str]] | None = None,
) -> Task:
    """Create a mock Task object for testing."""
    return Task(
        gid=gid,
        name=name,
        completed=completed,
        due_on=due_on,
        projects=[ProjectCompact(gid=p[0], name=p[1]) for p in (projects or [])],
    )


def _create_mock_user(workspaces: list[tuple[str, str]]) -> MagicMock:
    """Create a mock User object for testing."""
    user = MagicMock()
    user.workspaces = [WorkspaceCompact(gid=ws[0], name=ws[1]) for ws in workspaces]
    return user


def test_get_tasks_returns_tasks() -> None:
    """Test tasks endpoint returns user's tasks."""
    mock_tasks = [
        _create_mock_task(
            "123",
            "Test Task 1",
            False,
            due_on=date(2024, 12, 31),
            projects=[("proj1", "Project A")],
        ),
        _create_mock_task("456", "Test Task 2", True),
    ]
    mock_user = _create_mock_user([("ws1", "Workspace 1")])

    mock_client = MagicMock()
    mock_client.users.me.return_value = mock_user
    mock_client.tasks.get_all.return_value = mock_tasks

    from asana_tracker.asana.dependencies import get_asana_client

    app.dependency_overrides[get_asana_client] = lambda: mock_client

    try:
        response = client.get("/tasks")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert len(data["tasks"]) == 2
    assert data["tasks"][0]["gid"] == "123"
    assert data["tasks"][0]["name"] == "Test Task 1"
    assert data["tasks"][0]["completed"] is False
    assert data["tasks"][0]["due_on"] == "2024-12-31"
    assert data["tasks"][0]["projects"] == [{"gid": "proj1", "name": "Project A"}]
    assert data["tasks"][1]["gid"] == "456"
    assert data["tasks"][1]["completed"] is True


def test_get_tasks_returns_empty_list() -> None:
    """Test tasks endpoint returns empty list when no tasks."""
    mock_user = _create_mock_user([("ws1", "Workspace 1")])

    mock_client = MagicMock()
    mock_client.users.me.return_value = mock_user
    mock_client.tasks.get_all.return_value = []

    from asana_tracker.asana.dependencies import get_asana_client

    app.dependency_overrides[get_asana_client] = lambda: mock_client

    try:
        response = client.get("/tasks")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 0
    assert data["tasks"] == []


def test_get_tasks_with_completed_filter() -> None:
    """Test tasks endpoint filters by completion status."""
    mock_tasks = [
        _create_mock_task("1", "Done", True),
        _create_mock_task("2", "Pending", False),
    ]
    mock_user = _create_mock_user([("ws1", "Workspace 1")])

    mock_client = MagicMock()
    mock_client.users.me.return_value = mock_user
    mock_client.tasks.get_all.return_value = mock_tasks

    from asana_tracker.asana.dependencies import get_asana_client

    app.dependency_overrides[get_asana_client] = lambda: mock_client

    try:
        response = client.get("/tasks?completed=false")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    # The filter is applied locally, so only incomplete tasks should be returned
    assert data["count"] == 1
    assert data["tasks"][0]["gid"] == "2"
    assert data["tasks"][0]["completed"] is False


def test_get_tasks_with_date_filters() -> None:
    """Test tasks endpoint filters by due dates."""
    mock_tasks = [
        _create_mock_task("1", "Early", False, due_on=date(2024, 1, 15)),
        _create_mock_task("2", "Late", False, due_on=date(2024, 12, 15)),
    ]
    mock_user = _create_mock_user([("ws1", "Workspace 1")])

    mock_client = MagicMock()
    mock_client.users.me.return_value = mock_user
    mock_client.tasks.get_all.return_value = mock_tasks

    from asana_tracker.asana.dependencies import get_asana_client

    app.dependency_overrides[get_asana_client] = lambda: mock_client

    try:
        response = client.get("/tasks?due_after=2024-06-01&due_before=2024-12-31")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 1
    assert data["tasks"][0]["gid"] == "2"


def test_get_tasks_with_project_filter() -> None:
    """Test tasks endpoint filters by project."""
    mock_tasks = [
        _create_mock_task("1", "Task A", False, projects=[("p1", "Marketing")]),
        _create_mock_task("2", "Task B", False, projects=[("p2", "Engineering")]),
    ]
    mock_user = _create_mock_user([("ws1", "Workspace 1")])

    mock_client = MagicMock()
    mock_client.users.me.return_value = mock_user
    mock_client.tasks.get_all.return_value = mock_tasks

    from asana_tracker.asana.dependencies import get_asana_client

    app.dependency_overrides[get_asana_client] = lambda: mock_client

    try:
        response = client.get("/tasks?project=Marketing")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 1
    assert data["tasks"][0]["gid"] == "1"


def test_get_tasks_fetches_from_all_workspaces() -> None:
    """Test tasks endpoint fetches tasks from all user workspaces."""
    mock_tasks_ws1 = [_create_mock_task("1", "Task from WS1", False)]
    mock_tasks_ws2 = [_create_mock_task("2", "Task from WS2", False)]
    mock_user = _create_mock_user([("ws1", "Workspace 1"), ("ws2", "Workspace 2")])

    mock_client = MagicMock()
    mock_client.users.me.return_value = mock_user
    mock_client.tasks.get_all.side_effect = [mock_tasks_ws1, mock_tasks_ws2]

    from asana_tracker.asana.dependencies import get_asana_client

    app.dependency_overrides[get_asana_client] = lambda: mock_client

    try:
        response = client.get("/tasks")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert mock_client.tasks.get_all.call_count == 2
