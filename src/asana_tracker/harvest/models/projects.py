"""Project models for Harvest API."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel


class ProjectClient(BaseModel):
    """Client reference in a project."""

    id: int
    name: str | None = None
    currency: str | None = None


class Project(BaseModel):
    """Harvest project."""

    id: int
    name: str
    code: str | None = None
    is_active: bool
    is_billable: bool
    is_fixed_fee: bool
    bill_by: str
    budget: float | None = None
    budget_by: str
    budget_is_monthly: bool
    notify_when_over_budget: bool
    over_budget_notification_percentage: float | None = None
    show_budget_to_all: bool
    cost_budget: float | None = None
    cost_budget_include_expenses: bool
    hourly_rate: float | None = None
    fee: float | None = None
    notes: str | None = None
    starts_on: date | None = None
    ends_on: date | None = None
    client: ProjectClient
    created_at: datetime
    updated_at: datetime


class ProjectFilters(BaseModel):
    """Filters for listing projects."""

    is_active: bool | None = None
    client_id: int | None = None
    updated_since: datetime | None = None
    page: int | None = None
    per_page: int | None = None


BillByType = Literal["Project", "Tasks", "People", "none"]
BudgetByType = Literal["project", "project_cost", "task", "task_fees", "person", "none"]


class CreateProject(BaseModel):
    """Request body for creating a project."""

    client_id: int
    name: str
    is_billable: bool
    bill_by: BillByType
    budget_by: BudgetByType
    code: str | None = None
    is_active: bool | None = None
    is_fixed_fee: bool | None = None
    hourly_rate: float | None = None
    budget: float | None = None
    budget_is_monthly: bool | None = None
    notify_when_over_budget: bool | None = None
    over_budget_notification_percentage: float | None = None
    show_budget_to_all: bool | None = None
    cost_budget: float | None = None
    cost_budget_include_expenses: bool | None = None
    fee: float | None = None
    notes: str | None = None
    starts_on: date | None = None
    ends_on: date | None = None


class UpdateProject(BaseModel):
    """Request body for updating a project."""

    client_id: int | None = None
    name: str | None = None
    is_billable: bool | None = None
    bill_by: BillByType | None = None
    budget_by: BudgetByType | None = None
    code: str | None = None
    is_active: bool | None = None
    is_fixed_fee: bool | None = None
    hourly_rate: float | None = None
    budget: float | None = None
    budget_is_monthly: bool | None = None
    notify_when_over_budget: bool | None = None
    over_budget_notification_percentage: float | None = None
    show_budget_to_all: bool | None = None
    cost_budget: float | None = None
    cost_budget_include_expenses: bool | None = None
    fee: float | None = None
    notes: str | None = None
    starts_on: date | None = None
    ends_on: date | None = None
