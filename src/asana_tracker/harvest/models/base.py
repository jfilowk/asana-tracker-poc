"""Base models for Harvest API responses."""

from pydantic import BaseModel


class PaginationLinks(BaseModel):
    """Pagination links in API responses."""

    first: str
    last: str
    previous: str | None = None
    next: str | None = None


class PaginatedResponse(BaseModel):
    """Base model for paginated API responses."""

    per_page: int
    total_pages: int
    total_entries: int
    next_page: int | None = None
    previous_page: int | None = None
    page: int
    links: PaginationLinks
