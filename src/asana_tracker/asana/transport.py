"""Transport layer wrapping the Asana Python SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import asana
from asana.rest import ApiException

from asana_tracker.asana.exceptions import (
    AsanaAPIError,
    AsanaAuthError,
    AsanaForbiddenError,
    AsanaNotFoundError,
    AsanaRateLimitError,
    AsanaValidationError,
)

if TYPE_CHECKING:
    from collections.abc import Iterator


class AsanaTransport:
    """Transport layer wrapping the Asana Python SDK.

    Handles authentication, API calls, and error handling.
    """

    def __init__(self, access_token: str) -> None:
        """Initialize the transport.

        Args:
            access_token: Asana API access token.
        """
        configuration = asana.Configuration()
        configuration.access_token = access_token
        self._client = asana.ApiClient(configuration)

    def _handle_exception(self, e: ApiException) -> None:
        """Handle API exceptions and convert to typed errors.

        Args:
            e: The ApiException from the Asana SDK.

        Raises:
            AsanaAuthError: For 401 responses.
            AsanaForbiddenError: For 403 responses.
            AsanaNotFoundError: For 404 responses.
            AsanaValidationError: For 400 responses.
            AsanaRateLimitError: For 429 responses.
            AsanaAPIError: For other error responses.
        """
        status_code = e.status
        message = str(e.reason) if e.reason else "Unknown error"
        errors: list[dict[str, str]] = []

        # Try to parse error details from response body
        if e.body:
            try:
                import json

                body = json.loads(e.body)
                if "errors" in body:
                    errors = body["errors"]
                    if errors and "message" in errors[0]:
                        message = errors[0]["message"]
            except (json.JSONDecodeError, KeyError, IndexError):
                pass

        error_classes: dict[int, type[AsanaAPIError]] = {
            400: AsanaValidationError,
            401: AsanaAuthError,
            403: AsanaForbiddenError,
            404: AsanaNotFoundError,
            429: AsanaRateLimitError,
        }

        error_class = error_classes.get(status_code, AsanaAPIError)
        raise error_class(status_code, message, errors)

    @property
    def client(self) -> asana.ApiClient:
        """Get the underlying Asana API client."""
        return self._client

    def users_api(self) -> asana.UsersApi:
        """Get the Users API."""
        return asana.UsersApi(self._client)

    def tasks_api(self) -> asana.TasksApi:
        """Get the Tasks API."""
        return asana.TasksApi(self._client)

    def projects_api(self) -> asana.ProjectsApi:
        """Get the Projects API."""
        return asana.ProjectsApi(self._client)

    def workspaces_api(self) -> asana.WorkspacesApi:
        """Get the Workspaces API."""
        return asana.WorkspacesApi(self._client)

    def call(
        self,
        api_method: Any,
        *args: Any,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Call an API method with error handling.

        Args:
            api_method: The API method to call.
            *args: Positional arguments for the method.
            **kwargs: Keyword arguments for the method.

        Returns:
            The API response as a dictionary.

        Raises:
            AsanaAPIError: If the API returns an error.
        """
        try:
            return api_method(*args, **kwargs)  # type: ignore[no-any-return]
        except ApiException as e:
            self._handle_exception(e)
            raise  # This line is never reached but satisfies type checker

    def call_iter(
        self,
        api_method: Any,
        *args: Any,
        **kwargs: Any,
    ) -> Iterator[dict[str, Any]]:
        """Call an API method that returns an iterator with error handling.

        The Asana SDK returns PageIterator for list methods which handles
        pagination automatically.

        Args:
            api_method: The API method to call.
            *args: Positional arguments for the method.
            **kwargs: Keyword arguments for the method.

        Yields:
            Items from the paginated response.

        Raises:
            AsanaAPIError: If the API returns an error.
        """
        try:
            result = api_method(*args, **kwargs)
            yield from result
        except ApiException as e:
            self._handle_exception(e)
            raise  # This line is never reached but satisfies type checker

    def close(self) -> None:
        """Close the API client."""
        # The Asana SDK doesn't require explicit cleanup,
        # but we provide this for consistency with HarvestTransport
        pass
