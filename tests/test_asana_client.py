"""Tests for the Asana client module."""

from datetime import date
from unittest.mock import patch

import pytest
from asana.rest import ApiException

from asana_tracker.asana import (
    AsanaClient,
    ProjectCompact,
    Task,
    TaskFilters,
    User,
)
from asana_tracker.asana.exceptions import (
    AsanaAuthError,
    AsanaNotFoundError,
    AsanaRateLimitError,
)
from asana_tracker.asana.transport import AsanaTransport
from asana_tracker.main import _filter_tasks


class TestAsanaTransport:
    """Tests for AsanaTransport."""

    def test_transport_initializes_with_token(self) -> None:
        """Test that transport initializes with the access token."""
        transport = AsanaTransport("test_token")
        assert transport.client.configuration.access_token == "test_token"

    def test_transport_provides_api_accessors(self) -> None:
        """Test that transport provides API accessors."""
        transport = AsanaTransport("test_token")
        assert transport.users_api() is not None
        assert transport.tasks_api() is not None
        assert transport.projects_api() is not None
        assert transport.workspaces_api() is not None


class TestAsanaClient:
    """Tests for AsanaClient."""

    def test_client_context_manager(self) -> None:
        """Test client works as context manager."""
        with AsanaClient("token") as client:
            assert client.users is not None
            assert client.tasks is not None
            assert client.projects is not None
            assert client.workspaces is not None

    def test_client_has_resource_accessors(self) -> None:
        """Test client has all resource accessors."""
        client = AsanaClient("token")
        try:
            assert hasattr(client, "users")
            assert hasattr(client, "tasks")
            assert hasattr(client, "projects")
            assert hasattr(client, "workspaces")
        finally:
            client.close()


class TestUsersResource:
    """Tests for UsersResource."""

    def test_me_returns_user(self) -> None:
        """Test users.me() returns current user."""
        mock_response = {
            "gid": "123",
            "name": "John Doe",
            "email": "john@example.com",
            "workspaces": [{"gid": "ws1", "name": "Workspace 1"}],
        }

        with (
            patch.object(AsanaTransport, "call", return_value=mock_response),
            AsanaClient("token") as client,
        ):
            user = client.users.me()
            assert isinstance(user, User)
            assert user.gid == "123"
            assert user.name == "John Doe"
            assert user.email == "john@example.com"
            assert len(user.workspaces) == 1


class TestTasksResource:
    """Tests for TasksResource."""

    def test_list_tasks(self) -> None:
        """Test tasks.get_all() returns tasks."""
        mock_tasks = [
            {
                "gid": "1",
                "name": "Task 1",
                "completed": False,
                "due_on": "2024-01-15",
                "projects": [{"gid": "p1", "name": "Project A"}],
            },
            {
                "gid": "2",
                "name": "Task 2",
                "completed": True,
                "projects": [],
            },
        ]

        with (
            patch.object(AsanaTransport, "call_iter", return_value=iter(mock_tasks)),
            AsanaClient("token") as client,
        ):
            filters = TaskFilters(assignee="me", workspace="ws1")
            tasks = client.tasks.get_all(filters)
            assert len(tasks) == 2
            assert isinstance(tasks[0], Task)
            assert tasks[0].name == "Task 1"
            assert tasks[0].completed is False
            assert tasks[0].due_on == date(2024, 1, 15)

    def test_get_task(self) -> None:
        """Test tasks.get() returns a single task."""
        mock_task = {
            "gid": "123",
            "name": "Test Task",
            "completed": False,
            "due_on": "2024-06-15",
            "projects": [],
        }

        with (
            patch.object(AsanaTransport, "call", return_value=mock_task),
            AsanaClient("token") as client,
        ):
            task = client.tasks.get("123")
            assert isinstance(task, Task)
            assert task.gid == "123"
            assert task.name == "Test Task"


class TestErrorHandling:
    """Tests for error handling."""

    def test_auth_error_raises_asana_auth_error(self) -> None:
        """Test 401 response raises AsanaAuthError."""
        mock_exception = ApiException(status=401, reason="Unauthorized")
        mock_exception.body = '{"errors": [{"message": "Invalid token"}]}'

        transport = AsanaTransport("bad_token")
        with pytest.raises(AsanaAuthError) as exc_info:
            transport._handle_exception(mock_exception)
        assert exc_info.value.status_code == 401

    def test_not_found_error_raises_asana_not_found_error(self) -> None:
        """Test 404 response raises AsanaNotFoundError."""
        mock_exception = ApiException(status=404, reason="Not Found")
        mock_exception.body = '{"errors": [{"message": "Resource not found"}]}'

        transport = AsanaTransport("token")
        with pytest.raises(AsanaNotFoundError) as exc_info:
            transport._handle_exception(mock_exception)
        assert exc_info.value.status_code == 404

    def test_rate_limit_error_raises_asana_rate_limit_error(self) -> None:
        """Test 429 response raises AsanaRateLimitError."""
        mock_exception = ApiException(status=429, reason="Too Many Requests")
        mock_exception.body = "{}"

        transport = AsanaTransport("token")
        with pytest.raises(AsanaRateLimitError) as exc_info:
            transport._handle_exception(mock_exception)
        assert exc_info.value.status_code == 429


class TestFilterTasks:
    """Tests for _filter_tasks function in main.py."""

    def _make_task(
        self,
        gid: str,
        name: str,
        completed: bool,
        due_on: date | None = None,
        projects: list[dict[str, str]] | None = None,
    ) -> Task:
        """Helper to create Task objects for testing."""
        return Task(
            gid=gid,
            name=name,
            completed=completed,
            due_on=due_on,
            projects=[
                ProjectCompact(gid=p["gid"], name=p["name"]) for p in (projects or [])
            ],
        )

    def test_filter_completed_true(self) -> None:
        """Test filtering by completed=True."""
        tasks = [
            self._make_task("1", "Done", True),
            self._make_task("2", "Pending", False),
        ]

        result = _filter_tasks(tasks, completed=True)

        assert len(result) == 1
        assert result[0].gid == "1"

    def test_filter_completed_false(self) -> None:
        """Test filtering by completed=False."""
        tasks = [
            self._make_task("1", "Done", True),
            self._make_task("2", "Pending", False),
        ]

        result = _filter_tasks(tasks, completed=False)

        assert len(result) == 1
        assert result[0].gid == "2"

    def test_filter_due_before(self) -> None:
        """Test filtering by due_before date."""
        tasks = [
            self._make_task("1", "Early", False, due_on=date(2024, 1, 15)),
            self._make_task("2", "Late", False, due_on=date(2024, 6, 15)),
            self._make_task("3", "No date", False),
        ]

        result = _filter_tasks(tasks, due_before=date(2024, 3, 1))

        assert len(result) == 1
        assert result[0].gid == "1"

    def test_filter_due_after(self) -> None:
        """Test filtering by due_after date."""
        tasks = [
            self._make_task("1", "Early", False, due_on=date(2024, 1, 15)),
            self._make_task("2", "Late", False, due_on=date(2024, 6, 15)),
            self._make_task("3", "No date", False),
        ]

        result = _filter_tasks(tasks, due_after=date(2024, 3, 1))

        assert len(result) == 1
        assert result[0].gid == "2"

    def test_filter_project_by_name(self) -> None:
        """Test filtering by project name (case-insensitive partial match)."""
        tasks = [
            self._make_task(
                "1", "Task A", False, projects=[{"gid": "p1", "name": "Marketing"}]
            ),
            self._make_task(
                "2", "Task B", False, projects=[{"gid": "p2", "name": "Engineering"}]
            ),
            self._make_task("3", "Task C", False, projects=[]),
        ]

        result = _filter_tasks(tasks, project="market")

        assert len(result) == 1
        assert result[0].gid == "1"

    def test_filter_project_by_gid(self) -> None:
        """Test filtering by project GID."""
        tasks = [
            self._make_task(
                "1", "Task A", False, projects=[{"gid": "p1", "name": "Marketing"}]
            ),
            self._make_task(
                "2", "Task B", False, projects=[{"gid": "p2", "name": "Engineering"}]
            ),
        ]

        result = _filter_tasks(tasks, project="p2")

        assert len(result) == 1
        assert result[0].gid == "2"

    def test_filter_combined(self) -> None:
        """Test combining multiple filters."""
        tasks = [
            self._make_task(
                "1",
                "Done early",
                True,
                due_on=date(2024, 1, 15),
                projects=[{"gid": "p1", "name": "Work"}],
            ),
            self._make_task(
                "2",
                "Pending early",
                False,
                due_on=date(2024, 1, 20),
                projects=[{"gid": "p1", "name": "Work"}],
            ),
            self._make_task(
                "3",
                "Pending late",
                False,
                due_on=date(2024, 6, 15),
                projects=[{"gid": "p1", "name": "Work"}],
            ),
            self._make_task(
                "4",
                "Pending other",
                False,
                due_on=date(2024, 1, 18),
                projects=[{"gid": "p2", "name": "Personal"}],
            ),
        ]

        result = _filter_tasks(
            tasks,
            completed=False,
            due_before=date(2024, 2, 1),
            project="work",
        )

        assert len(result) == 1
        assert result[0].gid == "2"
