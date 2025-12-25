import pytest
from pydantic import ValidationError

from asana_tracker.config import ProjectConfig, Settings


class TestProjectConfig:
    """Test ProjectConfig model."""

    def test_project_config_creation(self) -> None:
        """Test creating a ProjectConfig instance."""
        project = ProjectConfig(id="123", alias="Test")
        assert project.id == "123"
        assert project.alias == "Test"


class TestSettingsValidation:
    """Test Settings validation for project IDs."""

    def test_valid_asana_projects_single(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test valid single Asana project configuration."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        settings = Settings()
        assert settings.asana_project_ids == "123:Marketing"

    def test_valid_asana_projects_multiple(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test valid multiple Asana projects configuration."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing,456:Dev,789:Sales")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        settings = Settings()
        assert settings.asana_project_ids == "123:Marketing,456:Dev,789:Sales"

    def test_valid_asana_projects_with_spaces(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test valid Asana projects with spaces in aliases."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing Team,456:Development")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:Client Work")

        settings = Settings()
        projects = settings.get_asana_projects()
        assert len(projects) == 2
        assert projects[0].alias == "Marketing Team"

    def test_invalid_asana_format_missing_colon(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test invalid Asana format without colon."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        with pytest.raises(
            ValidationError,
            match="Invalid format for ASANA_PROJECT_IDS. Expected 'id:alias,id:alias'",
        ):
            Settings()

    def test_invalid_asana_empty_id(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test invalid Asana format with empty ID."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", ":Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        with pytest.raises(
            ValidationError, match="Empty ID or alias in ASANA_PROJECT_IDS"
        ):
            Settings()

    def test_invalid_asana_empty_alias(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test invalid Asana format with empty alias."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        with pytest.raises(
            ValidationError, match="Empty ID or alias in ASANA_PROJECT_IDS"
        ):
            Settings()

    def test_duplicate_asana_project_ids(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test duplicate Asana project IDs are rejected."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing,123:Sales")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        with pytest.raises(
            ValidationError, match="Duplicate Asana project ID found: 123"
        ):
            Settings()

    def test_empty_asana_project_ids(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test empty ASANA_PROJECT_IDS is rejected."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        with pytest.raises(ValidationError, match="ASANA_PROJECT_IDS cannot be empty"):
            Settings()

    def test_valid_harvest_project(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test valid Harvest project configuration."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        settings = Settings()
        assert settings.harvest_project_id == "456:ClientWork"

    def test_invalid_harvest_format_missing_colon(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test invalid Harvest format without colon."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456ClientWork")

        with pytest.raises(
            ValidationError,
            match="Invalid format for HARVEST_PROJECT_ID. Expected 'id:alias'",
        ):
            Settings()

    def test_invalid_harvest_empty_id(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test invalid Harvest format with empty ID."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", ":ClientWork")

        with pytest.raises(
            ValidationError, match="Empty ID or alias in HARVEST_PROJECT_ID"
        ):
            Settings()

    def test_invalid_harvest_empty_alias(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test invalid Harvest format with empty alias."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:")

        with pytest.raises(
            ValidationError, match="Empty ID or alias in HARVEST_PROJECT_ID"
        ):
            Settings()

    def test_missing_asana_project_ids(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test missing ASANA_PROJECT_IDS field."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.delenv("ASANA_PROJECT_IDS", raising=False)
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "456:ClientWork")

        with pytest.raises(ValidationError, match="asana_project_ids"):
            Settings()

    def test_missing_harvest_project_id(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test missing HARVEST_PROJECT_ID field."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.delenv("HARVEST_PROJECT_ID", raising=False)

        with pytest.raises(ValidationError, match="harvest_project_id"):
            Settings()


class TestSettingsHelperMethods:
    """Test Settings helper methods for accessing projects."""

    def test_get_asana_projects(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test getting Asana projects list."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing,456:Dev,789:Sales")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "999:ClientWork")

        settings = Settings()
        projects = settings.get_asana_projects()

        assert len(projects) == 3
        assert projects[0].id == "123"
        assert projects[0].alias == "Marketing"
        assert projects[1].id == "456"
        assert projects[1].alias == "Dev"
        assert projects[2].id == "789"
        assert projects[2].alias == "Sales"

    def test_get_harvest_project(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test getting Harvest project."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "999:ClientWork")

        settings = Settings()
        project = settings.get_harvest_project()

        assert project.id == "999"
        assert project.alias == "ClientWork"

    def test_get_asana_project_by_alias_found(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test finding Asana project by alias."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing,456:Dev,789:Sales")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "999:ClientWork")

        settings = Settings()
        project = settings.get_asana_project_by_alias("Dev")

        assert project is not None
        assert project.id == "456"
        assert project.alias == "Dev"

    def test_get_asana_project_by_alias_not_found(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test not finding Asana project by alias."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing,456:Dev")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "999:ClientWork")

        settings = Settings()
        project = settings.get_asana_project_by_alias("NonExistent")

        assert project is None

    def test_get_asana_project_ids(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test getting list of Asana project IDs only."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing,456:Dev,789:Sales")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "999:ClientWork")

        settings = Settings()
        project_ids = settings.get_asana_project_ids()

        assert project_ids == ["123", "456", "789"]

    def test_get_harvest_project_id(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test getting Harvest project ID only."""
        monkeypatch.setenv("ASANA_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("ASANA_PROJECT_IDS", "123:Marketing")
        monkeypatch.setenv("HARVEST_ACCESS_TOKEN", "test_token")
        monkeypatch.setenv("HARVEST_ACCOUNT_ID", "test_account")
        monkeypatch.setenv("HARVEST_PROJECT_ID", "999:ClientWork")

        settings = Settings()
        project_id = settings.get_harvest_project_id()

        assert project_id == "999"
