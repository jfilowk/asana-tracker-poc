import os

import pytest


def pytest_configure(config: pytest.Config) -> None:  # noqa: ARG001
    """Set required environment variables before test collection."""
    os.environ.setdefault("ASANA_ACCESS_TOKEN", "test_token")
    os.environ.setdefault("ASANA_PROJECT_IDS", "123:Test,456:Dev")
    os.environ.setdefault("HARVEST_ACCESS_TOKEN", "test_harvest_token")
    os.environ.setdefault("HARVEST_ACCOUNT_ID", "test_account_id")
    os.environ.setdefault("HARVEST_PROJECT_ID", "789:TestProject")
    # Use in-memory SQLite for tests
    os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
