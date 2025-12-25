"""Asana API exceptions."""

from __future__ import annotations


class AsanaError(Exception):
    """Base exception for Asana API errors."""


class AsanaAPIError(AsanaError):
    """API returned an error response."""

    def __init__(
        self,
        status_code: int,
        message: str,
        errors: list[dict[str, str]] | None = None,
    ) -> None:
        self.status_code = status_code
        self.message = message
        self.errors = errors or []
        super().__init__(f"HTTP {status_code}: {message}")


class AsanaAuthError(AsanaAPIError):
    """401/403 authentication errors."""


class AsanaNotFoundError(AsanaAPIError):
    """404 resource not found."""


class AsanaValidationError(AsanaAPIError):
    """400 validation errors."""


class AsanaRateLimitError(AsanaAPIError):
    """429 rate limit exceeded."""


class AsanaForbiddenError(AsanaAPIError):
    """403 forbidden (premium feature, insufficient permissions)."""
