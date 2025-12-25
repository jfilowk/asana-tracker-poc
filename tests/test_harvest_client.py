"""Tests for the Harvest client."""

from datetime import date
from unittest.mock import MagicMock, patch

import pytest

from asana_tracker.harvest import (
    CreateTimeEntry,
    HarvestClient,
    TimeEntry,
    TimeEntryFilters,
    User,
    UserFilters,
)
from asana_tracker.harvest.exceptions import (
    HarvestAuthError,
    HarvestNotFoundError,
)
from asana_tracker.harvest.transport import HarvestTransport


class TestHarvestTransport:
    """Tests for HarvestTransport."""

    def test_transport_initializes_with_correct_headers(self) -> None:
        """Test that transport initializes with correct headers."""
        transport = HarvestTransport(
            access_token="test_token",
            account_id="12345",
        )
        try:
            headers = transport._client.headers
            assert headers["Authorization"] == "Bearer test_token"
            assert headers["Harvest-Account-Id"] == "12345"
            assert headers["Content-Type"] == "application/json"
        finally:
            transport.close()

    def test_transport_base_url(self) -> None:
        """Test that transport has correct base URL."""
        transport = HarvestTransport(
            access_token="test_token",
            account_id="12345",
        )
        try:
            base_url = str(transport._client.base_url).rstrip("/")
            assert base_url == "https://api.harvestapp.com/v2"
        finally:
            transport.close()


class TestHarvestClient:
    """Tests for HarvestClient."""

    def test_client_context_manager(self) -> None:
        """Test client works as context manager."""
        with HarvestClient("token", "account") as client:
            assert client.users is not None
            assert client.time_entries is not None
            assert client.projects is not None

    def test_client_has_resource_accessors(self) -> None:
        """Test client has all resource accessors."""
        client = HarvestClient("token", "account")
        try:
            assert hasattr(client, "users")
            assert hasattr(client, "time_entries")
            assert hasattr(client, "projects")
        finally:
            client.close()


class TestUsersResource:
    """Tests for UsersResource."""

    def test_me_returns_user(self) -> None:
        """Test users.me() returns current user."""
        mock_response = {
            "id": 1,
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "has_access_to_all_future_projects": True,
            "is_contractor": False,
            "is_active": True,
            "roles": ["admin"],
            "access_roles": ["administrator"],
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        }

        with (
            patch.object(HarvestTransport, "get", return_value=mock_response),
            HarvestClient("token", "account") as client,
        ):
            user = client.users.me()
            assert isinstance(user, User)
            assert user.id == 1
            assert user.first_name == "John"
            assert user.email == "john@example.com"

    def test_list_users_with_filters(self) -> None:
        """Test users.get_all() with filters."""
        mock_response = {
            "users": [
                {
                    "id": 1,
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john@example.com",
                    "has_access_to_all_future_projects": True,
                    "is_contractor": False,
                    "is_active": True,
                    "roles": [],
                    "access_roles": [],
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-01T00:00:00Z",
                }
            ]
        }

        with (
            patch.object(HarvestTransport, "get", return_value=mock_response) as mock,
            HarvestClient("token", "account") as client,
        ):
            filters = UserFilters(is_active=True)
            users = client.users.get_all(filters)
            assert len(users) == 1
            mock.assert_called_once()
            call_args = mock.call_args
            assert call_args[1]["params"]["is_active"] is True


class TestTimeEntriesResource:
    """Tests for TimeEntriesResource."""

    def test_list_time_entries(self) -> None:
        """Test time_entries.get_all() returns entries."""
        mock_response = {
            "time_entries": [
                {
                    "id": 1,
                    "spent_date": "2024-01-15",
                    "hours": 8.0,
                    "notes": "Working on project",
                    "is_locked": False,
                    "is_closed": False,
                    "is_billed": False,
                    "is_running": False,
                    "billable": True,
                    "budgeted": True,
                    "user": {"id": 1, "name": "John Doe"},
                    "client": {"id": 1, "name": "Acme"},
                    "project": {"id": 1, "name": "Website"},
                    "task": {"id": 1, "name": "Development"},
                    "created_at": "2024-01-15T09:00:00Z",
                    "updated_at": "2024-01-15T17:00:00Z",
                }
            ]
        }

        with (
            patch.object(HarvestTransport, "get", return_value=mock_response),
            HarvestClient("token", "account") as client,
        ):
            entries = client.time_entries.get_all()
            assert len(entries) == 1
            assert isinstance(entries[0], TimeEntry)
            assert entries[0].hours == 8.0

    def test_create_time_entry(self) -> None:
        """Test time_entries.create() creates entry."""
        mock_response = {
            "id": 1,
            "spent_date": "2024-01-15",
            "hours": 2.0,
            "notes": "New entry",
            "is_locked": False,
            "is_closed": False,
            "is_billed": False,
            "is_running": False,
            "billable": True,
            "budgeted": True,
            "user": {"id": 1, "name": "John Doe"},
            "client": {"id": 1, "name": "Acme"},
            "project": {"id": 1, "name": "Website"},
            "task": {"id": 1, "name": "Development"},
            "created_at": "2024-01-15T09:00:00Z",
            "updated_at": "2024-01-15T09:00:00Z",
        }

        with (
            patch.object(HarvestTransport, "post", return_value=mock_response),
            HarvestClient("token", "account") as client,
        ):
            data = CreateTimeEntry(
                project_id=1,
                task_id=1,
                spent_date=date(2024, 1, 15),
                hours=2.0,
                notes="New entry",
            )
            entry = client.time_entries.create(data)
            assert isinstance(entry, TimeEntry)
            assert entry.id == 1
            assert entry.hours == 2.0

    def test_stop_time_entry(self) -> None:
        """Test time_entries.stop() stops a running entry."""
        mock_response = {
            "id": 1,
            "spent_date": "2024-01-15",
            "hours": 2.5,
            "is_locked": False,
            "is_closed": False,
            "is_billed": False,
            "is_running": False,  # Now stopped
            "billable": True,
            "budgeted": True,
            "user": {"id": 1},
            "client": {"id": 1},
            "project": {"id": 1},
            "task": {"id": 1},
            "created_at": "2024-01-15T09:00:00Z",
            "updated_at": "2024-01-15T11:30:00Z",
        }

        with (
            patch.object(HarvestTransport, "patch", return_value=mock_response),
            HarvestClient("token", "account") as client,
        ):
            entry = client.time_entries.stop(1)
            assert entry.is_running is False


class TestTimeEntryFilters:
    """Tests for TimeEntryFilters model."""

    def test_filters_rename_from_to_fields(self) -> None:
        """Test that from_date/to_date are renamed to from/to in output."""
        filters = TimeEntryFilters(
            from_date=date(2024, 1, 1),
            to_date=date(2024, 1, 31),
        )
        data = filters.model_dump(exclude_none=True)
        assert "from" in data
        assert "to" in data
        assert "from_date" not in data
        assert "to_date" not in data


class TestErrorHandling:
    """Tests for error handling."""

    def test_auth_error_raises_harvest_auth_error(self) -> None:
        """Test 401 response raises HarvestAuthError."""
        mock_response = MagicMock()
        mock_response.is_success = False
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        mock_response.json.return_value = {"message": "Invalid token"}

        transport = HarvestTransport("bad_token", "account")
        try:
            with pytest.raises(HarvestAuthError) as exc_info:
                transport._handle_errors(mock_response)
            assert exc_info.value.status_code == 401
        finally:
            transport.close()

    def test_not_found_error_raises_harvest_not_found_error(self) -> None:
        """Test 404 response raises HarvestNotFoundError."""
        mock_response = MagicMock()
        mock_response.is_success = False
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        mock_response.json.return_value = {"message": "Resource not found"}

        transport = HarvestTransport("token", "account")
        try:
            with pytest.raises(HarvestNotFoundError) as exc_info:
                transport._handle_errors(mock_response)
            assert exc_info.value.status_code == 404
        finally:
            transport.close()
