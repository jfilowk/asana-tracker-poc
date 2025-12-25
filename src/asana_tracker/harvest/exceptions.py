"""Harvest API exceptions."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import httpx


class HarvestError(Exception):
    """Base exception for Harvest API errors."""


class HarvestAPIError(HarvestError):
    """API returned an error response."""

    def __init__(
        self,
        status_code: int,
        message: str,
        response: httpx.Response,
    ) -> None:
        self.status_code = status_code
        self.message = message
        self.response = response
        super().__init__(f"HTTP {status_code}: {message}")


class HarvestAuthError(HarvestAPIError):
    """401/403 authentication errors."""


class HarvestNotFoundError(HarvestAPIError):
    """404 resource not found."""


class HarvestValidationError(HarvestAPIError):
    """422 validation errors."""


class HarvestRateLimitError(HarvestAPIError):
    """429 rate limit exceeded."""
