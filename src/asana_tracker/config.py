from functools import lru_cache

from pydantic import BaseModel, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProjectConfig(BaseModel):
    """Configuration for a single project."""

    id: str
    alias: str


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "Asana Tracker"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///./asana_tracker.db"

    # Asana
    asana_access_token: SecretStr
    asana_project_ids: str

    # Harvest
    harvest_access_token: SecretStr
    harvest_account_id: str
    harvest_project_id: str

    @model_validator(mode="after")
    def validate_project_ids(self) -> "Settings":
        """Validate project ID formats."""
        # Validate Asana project IDs
        self._validate_asana_project_ids()
        # Validate Harvest project ID
        self._validate_harvest_project_id()
        return self

    def _validate_asana_project_ids(self) -> None:
        """Validate Asana project IDs format."""
        projects_str = self.asana_project_ids.strip()
        if not projects_str:
            raise ValueError("ASANA_PROJECT_IDS cannot be empty")

        seen_ids: set[str] = set()
        for project_str in projects_str.split(","):
            project_str = project_str.strip()
            if ":" not in project_str:
                raise ValueError(
                    f"Invalid format for ASANA_PROJECT_IDS. Expected 'id:alias,id:alias'. Got: {project_str}"
                )

            parts = project_str.split(":", 1)
            if len(parts) != 2:
                raise ValueError(
                    f"Invalid format for ASANA_PROJECT_IDS. Expected 'id:alias'. Got: {project_str}"
                )

            project_id, alias = parts
            project_id = project_id.strip()
            alias = alias.strip()

            if not project_id or not alias:
                raise ValueError(
                    f"Empty ID or alias in ASANA_PROJECT_IDS: {project_str}"
                )

            if project_id in seen_ids:
                raise ValueError(f"Duplicate Asana project ID found: {project_id}")

            seen_ids.add(project_id)

    def _validate_harvest_project_id(self) -> None:
        """Validate Harvest project ID format."""
        project_str = self.harvest_project_id.strip()
        if not project_str:
            raise ValueError("HARVEST_PROJECT_ID cannot be empty")

        if ":" not in project_str:
            raise ValueError(
                f"Invalid format for HARVEST_PROJECT_ID. Expected 'id:alias'. Got: {project_str}"
            )

        parts = project_str.split(":", 1)
        if len(parts) != 2:
            raise ValueError(
                f"Invalid format for HARVEST_PROJECT_ID. Expected 'id:alias'. Got: {project_str}"
            )

        project_id, alias = parts
        project_id = project_id.strip()
        alias = alias.strip()

        if not project_id or not alias:
            raise ValueError(f"Empty ID or alias in HARVEST_PROJECT_ID: {project_str}")

    def get_asana_projects(self) -> list[ProjectConfig]:
        """Get list of configured Asana projects."""
        projects: list[ProjectConfig] = []
        for project_str in self.asana_project_ids.split(","):
            project_str = project_str.strip()
            project_id, alias = project_str.split(":", 1)
            projects.append(ProjectConfig(id=project_id.strip(), alias=alias.strip()))
        return projects

    def get_harvest_project(self) -> ProjectConfig:
        """Get configured Harvest project."""
        project_id, alias = self.harvest_project_id.split(":", 1)
        return ProjectConfig(id=project_id.strip(), alias=alias.strip())

    def get_asana_project_by_alias(self, alias: str) -> ProjectConfig | None:
        """Get Asana project by alias."""
        for project in self.get_asana_projects():
            if project.alias == alias:
                return project
        return None

    def get_asana_project_ids(self) -> list[str]:
        """Get list of Asana project IDs only."""
        return [project.id for project in self.get_asana_projects()]

    def get_harvest_project_id(self) -> str:
        """Get Harvest project ID only."""
        return self.get_harvest_project().id


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance for dependency injection."""
    return Settings()
