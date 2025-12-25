"""HTTP transport layer for Harvest API."""

from __future__ import annotations

from typing import Any

import httpx

from asana_tracker.harvest.exceptions import (
    HarvestAPIError,
    HarvestAuthError,
    HarvestNotFoundError,
    HarvestRateLimitError,
    HarvestValidationError,
)


class HarvestTransport:
    """HTTP transport layer for Harvest API.

    Handles authentication, headers, and error handling.
    """

    BASE_URL = "https://api.harvestapp.com/v2"

    def __init__(
        self,
        access_token: str,
        account_id: str,
        timeout: float = 30.0,
    ) -> None:
        """Initialize the transport.

        Args:
            access_token: Harvest API access token.
            account_id: Harvest account ID.
            timeout: Request timeout in seconds.
        """
        self._client = httpx.Client(
            base_url=self.BASE_URL,
            headers={
                "User-Agent": "Asana Tracker",
                "Authorization": f"Bearer {access_token}",
                "Harvest-Account-Id": account_id,
                "Content-Type": "application/json",
            },
            timeout=timeout,
        )

    def _handle_errors(self, response: httpx.Response) -> None:
        """Handle HTTP error responses.

        Args:
            response: The HTTP response to check.

        Raises:
            HarvestAuthError: For 401/403 responses.
            HarvestNotFoundError: For 404 responses.
            HarvestValidationError: For 422 responses.
            HarvestRateLimitError: For 429 responses.
            HarvestAPIError: For other error responses.
        """
        if response.is_success:
            return

        status_code = response.status_code
        try:
            error_data = response.json()
            message = error_data.get("message", error_data.get("error", response.text))
        except Exception:
            message = response.text

        error_classes: dict[int, type[HarvestAPIError]] = {
            401: HarvestAuthError,
            403: HarvestAuthError,
            404: HarvestNotFoundError,
            422: HarvestValidationError,
            429: HarvestRateLimitError,
        }

        error_class = error_classes.get(status_code, HarvestAPIError)
        raise error_class(status_code, message, response)

    def request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Make an HTTP request.

        Args:
            method: HTTP method (GET, POST, PATCH, DELETE).
            path: API path (e.g., "/users/me").
            **kwargs: Additional arguments passed to httpx.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            HarvestAPIError: If the API returns an error.
        """
        response = self._client.request(method, path, **kwargs)
        self._handle_errors(response)
        if response.content:
            return response.json()  # type: ignore[no-any-return]
        return {}

    def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a GET request.

        Args:
            path: API path.
            params: Query parameters.

        Returns:
            Parsed JSON response.
        """
        return self.request("GET", path, params=params)

    def post(self, path: str, json: dict[str, Any]) -> dict[str, Any]:
        """Make a POST request.

        Args:
            path: API path.
            json: Request body.

        Returns:
            Parsed JSON response.
        """
        return self.request("POST", path, json=json)

    def patch(self, path: str, json: dict[str, Any]) -> dict[str, Any]:
        """Make a PATCH request.

        Args:
            path: API path.
            json: Request body.

        Returns:
            Parsed JSON response.
        """
        return self.request("PATCH", path, json=json)

    def delete(self, path: str) -> None:
        """Make a DELETE request.

        Args:
            path: API path.
        """
        self.request("DELETE", path)

    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()
