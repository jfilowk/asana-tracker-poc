"""User models for Harvest API."""

from datetime import datetime

from pydantic import BaseModel


class User(BaseModel):
    """Harvest user."""

    id: int
    first_name: str
    last_name: str
    email: str
    telephone: str | None = None
    timezone: str | None = None
    has_access_to_all_future_projects: bool
    is_contractor: bool
    is_active: bool
    weekly_capacity: int | None = None
    default_hourly_rate: float | None = None
    cost_rate: float | None = None
    roles: list[str]
    access_roles: list[str]
    avatar_url: str | None = None
    created_at: datetime
    updated_at: datetime


class UserFilters(BaseModel):
    """Filters for listing users."""

    is_active: bool | None = None
    updated_since: datetime | None = None
    page: int | None = None
    per_page: int | None = None


class CreateUser(BaseModel):
    """Request body for creating a user."""

    first_name: str
    last_name: str
    email: str
    timezone: str | None = None
    has_access_to_all_future_projects: bool | None = None
    is_contractor: bool | None = None
    is_active: bool | None = None
    weekly_capacity: int | None = None
    default_hourly_rate: float | None = None
    cost_rate: float | None = None
    roles: list[str] | None = None
    access_roles: list[str] | None = None


class UpdateUser(BaseModel):
    """Request body for updating a user."""

    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    timezone: str | None = None
    has_access_to_all_future_projects: bool | None = None
    is_contractor: bool | None = None
    is_active: bool | None = None
    weekly_capacity: int | None = None
    default_hourly_rate: float | None = None
    cost_rate: float | None = None
    roles: list[str] | None = None
    access_roles: list[str] | None = None
