"""Tests for the users module."""

import tempfile
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from asana_tracker.database.dependencies import get_db_session
from asana_tracker.main import app
from asana_tracker.users.models import User, UserAsanaAccount
from asana_tracker.users.repository import UserRepository


@pytest.fixture
def test_db_path():
    """Create a temporary database file."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        path = Path(f.name)
    yield path
    # Clean up
    if path.exists():
        path.unlink()


@pytest.fixture
def test_engine(test_db_path):
    """Create a test database engine with temp file SQLite."""
    engine = create_engine(
        f"sqlite:///{test_db_path}",
        connect_args={"check_same_thread": False},
    )
    # Import models to ensure they're registered with SQLModel

    SQLModel.metadata.create_all(engine)
    yield engine
    # Clean up
    engine.dispose()


@pytest.fixture
def client(test_engine):
    """Create a test client with overridden database session and engine."""

    def override_get_db_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_db_session] = override_get_db_session

    # Patch get_engine to use test engine for create_db_and_tables in lifespan
    with (
        patch("asana_tracker.database.engine.get_engine", return_value=test_engine),
        TestClient(app) as test_client,
    ):
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_user(test_engine) -> User:
    """Create a sample user for testing."""
    with Session(test_engine) as session:
        user = User(
            email="test@example.com",
            secondary_emails=["alt@example.com"],
            name="Test User",
            harvest_id=12345,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        # Add an Asana account
        account = UserAsanaAccount(
            user_id=user.id,
            asana_gid="asana-123",
            workspace_gid="ws-456",
            workspace_name="Test Workspace",
        )
        session.add(account)
        session.commit()
        session.refresh(user)

        return user


class TestListUsers:
    """Tests for GET /users endpoint."""

    def test_returns_empty_list_when_no_users(self, client):
        """Test that empty list is returned when no users exist."""
        response = client.get("/users")
        assert response.status_code == 200
        data = response.json()
        assert data["users"] == []
        assert data["count"] == 0

    def test_returns_all_users(self, client, sample_user):  # noqa: ARG002
        """Test that all users are returned."""
        response = client.get("/users")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert len(data["users"]) == 1
        user = data["users"][0]
        assert user["email"] == "test@example.com"
        assert user["name"] == "Test User"
        assert user["harvest_id"] == 12345
        assert len(user["asana_accounts"]) == 1
        assert user["asana_accounts"][0]["asana_gid"] == "asana-123"


class TestGetUser:
    """Tests for GET /users/{user_id} endpoint."""

    def test_returns_user_by_id(self, client, sample_user):
        """Test that user is returned by ID."""
        response = client.get(f"/users/{sample_user.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_user.id
        assert data["email"] == "test@example.com"
        assert data["secondary_emails"] == ["alt@example.com"]

    def test_returns_404_for_nonexistent_user(self, client):
        """Test that 404 is returned for nonexistent user."""
        response = client.get("/users/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestDeleteUser:
    """Tests for DELETE /users/{user_id} endpoint."""

    def test_deletes_user(self, client, sample_user, test_engine):
        """Test that user is deleted."""
        response = client.delete(f"/users/{sample_user.id}")
        assert response.status_code == 204

        # Verify user is deleted
        with Session(test_engine) as session:
            user = session.get(User, sample_user.id)
            assert user is None

    def test_returns_404_for_nonexistent_user(self, client):
        """Test that 404 is returned when deleting nonexistent user."""
        response = client.delete("/users/99999")
        assert response.status_code == 404


class TestSyncUsers:
    """Tests for POST /users/sync endpoint."""

    def test_sync_creates_users_with_matching_accounts(self, client):
        """Test that sync creates users when Asana and Harvest accounts match."""
        # Mock Harvest client
        mock_harvest_user = MagicMock()
        mock_harvest_user.id = 100
        mock_harvest_user.email = "user@example.com"
        mock_harvest_user.first_name = "John"
        mock_harvest_user.last_name = "Doe"

        mock_harvest_client = MagicMock()
        mock_harvest_client.users.get_all.return_value = [mock_harvest_user]

        # Mock Asana client
        mock_workspace = MagicMock()
        mock_workspace.gid = "ws-1"
        mock_workspace.name = "Workspace"

        mock_asana_user = MagicMock()
        mock_asana_user.gid = "asana-user-1"
        mock_asana_user.email = "user@example.com"
        mock_asana_user.name = "John Doe"
        mock_asana_user.workspaces = [mock_workspace]

        mock_asana_me = MagicMock()
        mock_asana_me.workspaces = [mock_workspace]

        mock_asana_client = MagicMock()
        mock_asana_client.users.me.return_value = mock_asana_me
        mock_asana_client.users.get_all.return_value = [mock_asana_user]

        from asana_tracker.asana.dependencies import get_asana_client
        from asana_tracker.harvest.dependencies import get_harvest_client

        app.dependency_overrides[get_asana_client] = lambda: mock_asana_client
        app.dependency_overrides[get_harvest_client] = lambda: mock_harvest_client

        try:
            response = client.post("/users/sync")
        finally:
            # Only clear the clients, keep db session override
            app.dependency_overrides.pop(get_asana_client, None)
            app.dependency_overrides.pop(get_harvest_client, None)

        assert response.status_code == 200
        data = response.json()
        assert data["errors"] == []
        assert data["created"] == 1
        assert data["updated"] == 0
        assert data["skipped"] == 0

    def test_sync_skips_users_without_asana_account(self, client):
        """Test that sync skips Harvest users without matching Asana account."""
        # Mock Harvest client with a user
        mock_harvest_user = MagicMock()
        mock_harvest_user.id = 100
        mock_harvest_user.email = "harvest-only@example.com"
        mock_harvest_user.first_name = "Jane"
        mock_harvest_user.last_name = "Doe"

        mock_harvest_client = MagicMock()
        mock_harvest_client.users.get_all.return_value = [mock_harvest_user]

        # Mock Asana client with no matching users
        mock_asana_me = MagicMock()
        mock_asana_me.workspaces = [MagicMock(gid="ws-1", name="Workspace")]

        mock_asana_client = MagicMock()
        mock_asana_client.users.me.return_value = mock_asana_me
        mock_asana_client.users.get_all.return_value = []

        from asana_tracker.asana.dependencies import get_asana_client
        from asana_tracker.harvest.dependencies import get_harvest_client

        app.dependency_overrides[get_asana_client] = lambda: mock_asana_client
        app.dependency_overrides[get_harvest_client] = lambda: mock_harvest_client

        try:
            response = client.post("/users/sync")
        finally:
            app.dependency_overrides.pop(get_asana_client, None)
            app.dependency_overrides.pop(get_harvest_client, None)

        assert response.status_code == 200
        data = response.json()
        assert data["created"] == 0
        assert data["skipped"] == 1


class TestUserRepository:
    """Tests for UserRepository."""

    def test_find_by_any_email_finds_primary(self, test_engine, sample_user):
        """Test that find_by_any_email finds user by primary email."""
        with Session(test_engine) as session:
            repo = UserRepository(session)
            found = repo.find_by_any_email("test@example.com")
            assert found is not None
            assert found.id == sample_user.id

    def test_find_by_any_email_returns_none_for_unknown(self, test_engine):
        """Test that find_by_any_email returns None for unknown email."""
        with Session(test_engine) as session:
            repo = UserRepository(session)
            found = repo.find_by_any_email("unknown@example.com")
            assert found is None

    def test_get_by_harvest_id(self, test_engine, sample_user):
        """Test getting user by Harvest ID."""
        with Session(test_engine) as session:
            repo = UserRepository(session)
            found = repo.get_by_harvest_id(12345)
            assert found is not None
            assert found.id == sample_user.id

    def test_all_emails_method(self, sample_user):
        """Test that all_emails returns primary and secondary emails."""
        emails = sample_user.all_emails()
        assert emails == ["test@example.com", "alt@example.com"]
