# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build & Development Commands

```bash
make install-dev    # Install all dependencies (uses uv)
make run            # Start dev server at http://localhost:8000
make test           # Run tests with coverage
make lint           # Run ruff linter
make format         # Format code with ruff
make type-check     # Run mypy
make all            # Run format, lint, type-check, and test
```

### Database Commands

```bash
uv run alembic upgrade head      # Apply all pending migrations
uv run alembic downgrade -1      # Rollback last migration
uv run alembic current           # Show current migration revision
uv run alembic history           # Show migration history
uv run alembic revision --autogenerate -m "description"  # Create new migration
```

Run a single test:
```bash
uv run pytest tests/test_main.py::test_health -v
```

## Architecture

This is a FastAPI application using a **src layout** with `uv` as the package manager. It integrates with two external APIs: Asana (for task management) and Harvest (for time tracking).

### Core Files
- **`src/asana_tracker/main.py`** - FastAPI app instance and route definitions
- **`src/asana_tracker/config.py`** - Settings via pydantic-settings (loads from `.env`)

### Asana Module (`src/asana_tracker/asana/`)
A wrapper around the `asana` Python SDK using a resource-based pattern:

- **`client.py`** - `AsanaClient` class, entry point for all Asana API calls (context manager)
- **`transport.py`** - Wraps `asana.ApiClient`, handles error conversion to typed exceptions
- **`dependencies.py`** - FastAPI dependency injection (`AsanaClientDep`)
- **`exceptions.py`** - Typed exceptions (`AsanaAuthError`, `AsanaNotFoundError`, `AsanaRateLimitError`, etc.)
- **`resources/`** - Resource classes (`TasksResource`, `ProjectsResource`, `UsersResource`, `WorkspacesResource`)
- **`models/`** - Pydantic models for API request/response data

### Harvest Module (`src/asana_tracker/harvest/`)
A custom Harvest API client using the same resource-based pattern:

- **`client.py`** - `HarvestClient` class, entry point for all Harvest API calls (context manager)
- **`transport.py`** - HTTP layer using `httpx`, handles auth headers and error responses
- **`dependencies.py`** - FastAPI dependency injection (`HarvestClientDep`)
- **`exceptions.py`** - Typed exceptions (`HarvestAuthError`, `HarvestNotFoundError`, `HarvestRateLimitError`, etc.)
- **`resources/`** - Resource classes (`TimeEntriesResource`, `ProjectsResource`, `UsersResource`)
- **`models/`** - Pydantic models for API request/response data

Both modules follow the same pattern: Resources inherit from `BaseResource` which provides common CRUD methods (`get_all`, `get`, `create`, `update`, `delete`).

### Database Module (`src/asana_tracker/database/`)
SQLite persistence layer using SQLModel (SQLAlchemy + Pydantic):

- **`engine.py`** - Engine factory with connection caching, `create_db_and_tables()` utility
- **`dependencies.py`** - FastAPI session dependency (`SessionDep`)

The database URL is configured via `DATABASE_URL` environment variable (defaults to `sqlite:///./asana_tracker.db`).

### Users Module (`src/asana_tracker/users/`)
User management with relationships to Asana and Harvest:

- **`models.py`** - `User` and `UserAsanaAccount` SQLModel entities
- **`repository.py`** - CRUD operations with email matching logic
- **`services.py`** - `UserSyncService` for syncing users from Asana/Harvest
- **`router.py`** - REST API endpoints
- **`exceptions.py`** - `UserNotFoundError` exception

#### Data Model

```
User (1) ←→ (N) UserAsanaAccount
  │
  ├── email (primary, unique)
  ├── secondary_emails (JSON array)
  ├── name
  ├── harvest_id (unique) → links to Harvest
  └── asana_accounts[] → links to Asana via UserAsanaAccount
        ├── asana_gid (unique)
        ├── workspace_gid
        └── workspace_name
```

A user requires both a Harvest account and at least one Asana account to exist.

#### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/users` | List all users with their Asana accounts |
| GET | `/users/{id}` | Get a specific user by ID |
| POST | `/users/sync` | Sync users from Harvest, matching with Asana by email |
| DELETE | `/users/{id}` | Delete a user and their Asana accounts |

#### Email Matching Logic

When syncing, users are matched between systems by email:
1. First checks primary email
2. Then checks secondary_emails array
3. Case-insensitive comparison

### Alembic Migrations (`alembic/`)
Database schema migrations using Alembic with SQLModel integration:

- **`alembic.ini`** - Alembic configuration
- **`env.py`** - Migration environment with SQLModel metadata and batch mode
- **`versions/`** - Migration scripts

#### Configuration Notes

- **Batch mode enabled**: Required for SQLite `ALTER TABLE` support (`render_as_batch=True`)
- **Database URL**: Read from `DATABASE_URL` env var, not from app Settings (avoids API token requirements during migrations)
- **SQLModel metadata**: Uses `SQLModel.metadata` for autogenerate support
- **Model imports**: All models must be imported in `env.py` for autogenerate to detect them

#### Creating New Migrations

1. Make changes to models in `src/asana_tracker/users/models.py`
2. Import any new models in `alembic/env.py`
3. Generate migration:
   ```bash
   uv run alembic revision --autogenerate -m "description of changes"
   ```
4. Review generated migration in `alembic/versions/`
5. Apply migration:
   ```bash
   uv run alembic upgrade head
   ```

## Code Standards

### Type Annotations
- Strict mypy is enabled - all functions must have complete type annotations
- Use `dict[str, str]` syntax (Python 3.12+), not `Dict[str, str]`
- Use `list[Item]`, `set[int]`, etc. for generic types
- For optional values, use `str | None` not `Optional[str]`

### Import Ordering (enforced by ruff isort)
1. Standard library imports
2. Third-party imports
3. First-party imports (`from asana_tracker...`)

Imports are auto-sorted by `make format`.

### Linting Rules (ruff)
Enabled rule sets: pycodestyle (E/W), Pyflakes (F), isort (I), flake8-bugbear (B), flake8-comprehensions (C4), pyupgrade (UP), unused-arguments (ARG), simplify (SIM).

B008 is ignored - FastAPI Depends() in function defaults is allowed.

### FastAPI Patterns
- Define routes with async functions
- Use Pydantic models for request/response schemas
- Return type annotations are required on all endpoints
- Use dependency injection via `Depends()` for shared logic
- Configuration via `Settings` class in `config.py`, loaded from environment variables

### Testing Patterns
- Use `TestClient` from `fastapi.testclient` for sync endpoint tests
- Use `httpx.AsyncClient` for async endpoint tests
- pytest-asyncio is configured with `asyncio_mode = "auto"`
- Coverage is collected automatically on test runs

#### Database Testing
- Tests use temporary SQLite files (not `:memory:`) to ensure proper isolation
- Override `get_db_session` dependency in test fixtures
- Use `SQLModel.metadata.create_all()` in fixtures instead of Alembic
- Clean up temp database files after tests

### Adding New Dependencies
```bash
uv add package-name           # Production dependency
uv add --dev package-name     # Development dependency
```

### Environment Configuration
Settings are defined in `config.py` using pydantic-settings. Add new settings as class attributes with type annotations and defaults. Environment variables and `.env` file are loaded automatically.

Key settings:
- `ASANA_ACCESS_TOKEN` - Asana API personal access token
- `ASANA_PROJECT_IDS` - Comma-separated list of Asana project IDs with aliases (format: `id:alias,id:alias`)
- `HARVEST_ACCESS_TOKEN` - Harvest API access token
- `HARVEST_ACCOUNT_ID` - Harvest account ID
- `HARVEST_PROJECT_ID` - Harvest project ID with alias (format: `id:alias`)
- `DATABASE_URL` - Database connection URL (default: `sqlite:///./asana_tracker.db`)

#### Project ID Configuration

Both Asana and Harvest project IDs must be configured with aliases for identification:

**Format:**
- `ASANA_PROJECT_IDS`: Multiple projects as `id:alias,id:alias,id:alias`
- `HARVEST_PROJECT_ID`: Single project as `id:alias`

**Example:**
```bash
ASANA_PROJECT_IDS=123456789:Marketing,987654321:Development,456789123:Sales
HARVEST_PROJECT_ID=12345:ClientWork
```

**Validation:**
- Both settings are required
- IDs and aliases cannot be empty
- Asana project IDs must be unique (no duplicates)
- Format must follow `id:alias` pattern

**Access in code:**
```python
settings = get_settings()

# Get all Asana projects
projects = settings.get_asana_projects()  # Returns list[ProjectConfig]

# Get Harvest project
harvest = settings.get_harvest_project()  # Returns ProjectConfig

# Helper methods
project_ids = settings.get_asana_project_ids()  # Returns list[str]
harvest_id = settings.get_harvest_project_id()  # Returns str
project = settings.get_asana_project_by_alias("Marketing")  # Returns ProjectConfig | None
```

Database files (`*.db`, `*.db-journal`) are excluded from git.

## Git Commit Conventions

- Do NOT include Claude Code footer or Co-Authored-By lines in commit messages
- Use conventional commit style when appropriate (feat:, fix:, chore:, docs:, etc.)
