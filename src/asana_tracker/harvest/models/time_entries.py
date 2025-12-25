"""Time entry models for Harvest API."""

from datetime import date, datetime

from pydantic import BaseModel


class TimeEntryUser(BaseModel):
    """User reference in a time entry."""

    id: int
    name: str | None = None


class TimeEntryClient(BaseModel):
    """Client reference in a time entry."""

    id: int
    name: str | None = None
    currency: str | None = None


class TimeEntryProject(BaseModel):
    """Project reference in a time entry."""

    id: int
    name: str | None = None
    code: str | None = None


class TimeEntryTask(BaseModel):
    """Task reference in a time entry."""

    id: int
    name: str | None = None


class TimeEntryExternalReference(BaseModel):
    """External reference in a time entry."""

    id: str
    group_id: str | None = None
    account_id: str | None = None
    permalink: str | None = None


class TimeEntry(BaseModel):
    """Harvest time entry."""

    id: int
    spent_date: date
    hours: float
    hours_without_timer: float | None = None
    rounded_hours: float | None = None
    notes: str | None = None
    is_locked: bool
    locked_reason: str | None = None
    is_closed: bool
    is_billed: bool
    timer_started_at: datetime | None = None
    started_time: str | None = None
    ended_time: str | None = None
    is_running: bool
    billable: bool
    budgeted: bool
    billable_rate: float | None = None
    cost_rate: float | None = None
    user: TimeEntryUser
    client: TimeEntryClient
    project: TimeEntryProject
    task: TimeEntryTask
    external_reference: TimeEntryExternalReference | None = None
    created_at: datetime
    updated_at: datetime


class TimeEntryFilters(BaseModel):
    """Filters for listing time entries."""

    user_id: int | None = None
    client_id: int | None = None
    project_id: int | None = None
    task_id: int | None = None
    external_reference_id: str | None = None
    is_billed: bool | None = None
    is_running: bool | None = None
    updated_since: datetime | None = None
    from_date: date | None = None
    to_date: date | None = None
    page: int | None = None
    per_page: int | None = None

    def model_dump(self, **kwargs: object) -> dict[str, object]:
        """Override to rename from_date/to_date to from/to."""
        data: dict[str, object] = super().model_dump(**kwargs)  # type: ignore[arg-type]
        if "from_date" in data:
            data["from"] = data.pop("from_date")
        if "to_date" in data:
            data["to"] = data.pop("to_date")
        return data


class CreateTimeEntry(BaseModel):
    """Request body for creating a time entry."""

    project_id: int
    task_id: int
    spent_date: date
    user_id: int | None = None
    hours: float | None = None
    notes: str | None = None
    started_time: str | None = None
    ended_time: str | None = None
    external_reference: TimeEntryExternalReference | None = None


class UpdateTimeEntry(BaseModel):
    """Request body for updating a time entry."""

    project_id: int | None = None
    task_id: int | None = None
    spent_date: date | None = None
    hours: float | None = None
    notes: str | None = None
    started_time: str | None = None
    ended_time: str | None = None
    external_reference: TimeEntryExternalReference | None = None
