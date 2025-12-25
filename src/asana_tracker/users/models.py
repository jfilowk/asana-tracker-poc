"""User models for database and API."""

from datetime import UTC, datetime

from pydantic import BaseModel
from sqlalchemy import Column
from sqlalchemy.types import JSON
from sqlmodel import Field, Relationship, SQLModel


def _utc_now() -> datetime:
    """Return current UTC datetime."""
    return datetime.now(UTC)


class UserAsanaAccount(SQLModel, table=True):
    """Asana account linked to a user.

    A user can have multiple Asana accounts across different workspaces.
    """

    __tablename__ = "user_asana_accounts"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    asana_gid: str = Field(index=True, unique=True)
    workspace_gid: str = Field(index=True)
    workspace_name: str

    user: "User" = Relationship(back_populates="asana_accounts")


class User(SQLModel, table=True):
    """User database table.

    Links local user to Asana and Harvest accounts.
    A user must have at least one Asana account and exactly one Harvest account.
    """

    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    secondary_emails: list[str] = Field(
        default_factory=list, sa_column=Column(JSON, nullable=False)
    )
    name: str
    harvest_id: int = Field(index=True, unique=True)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)

    asana_accounts: list[UserAsanaAccount] = Relationship(back_populates="user")

    def all_emails(self) -> list[str]:
        """Return all emails (primary + secondary) for matching."""
        return [self.email, *self.secondary_emails]


class AsanaAccountResponse(BaseModel):
    """Asana account response model."""

    id: int
    asana_gid: str
    workspace_gid: str
    workspace_name: str


class UserResponse(BaseModel):
    """User response model for API."""

    id: int
    email: str
    secondary_emails: list[str]
    name: str
    harvest_id: int
    asana_accounts: list[AsanaAccountResponse]
    created_at: datetime
    updated_at: datetime


class UsersResponse(BaseModel):
    """Response model for list of users."""

    users: list[UserResponse]
    count: int


class UserSyncResult(BaseModel):
    """Result of user sync operation."""

    created: int
    updated: int
    skipped: int
    errors: list[str]
