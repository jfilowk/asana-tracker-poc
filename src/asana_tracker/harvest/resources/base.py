"""Base resource class with common CRUD operations."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, TypeVar

from pydantic import BaseModel

if TYPE_CHECKING:
    from asana_tracker.harvest.transport import HarvestTransport

T = TypeVar("T", bound=BaseModel)


class BaseResource:
    """Base class for API resources with common CRUD operations."""

    def __init__(self, transport: HarvestTransport) -> None:
        """Initialize the resource.

        Args:
            transport: The HTTP transport to use for requests.
        """
        self._transport = transport

    def _build_params(self, filters: BaseModel | None) -> dict[str, Any] | None:
        """Build query parameters from a filters model.

        Args:
            filters: Optional filters model.

        Returns:
            Dictionary of non-None filter values, or None if no filters.
        """
        if filters is None:
            return None
        return {k: v for k, v in filters.model_dump().items() if v is not None}

    def _list(
        self,
        path: str,
        response_key: str,
        model: type[T],
        params: dict[str, Any] | None = None,
    ) -> list[T]:
        """List resources.

        Args:
            path: API path.
            response_key: Key in the response containing the list.
            model: Pydantic model to parse items into.
            params: Optional query parameters.

        Returns:
            List of parsed model instances.
        """
        response = self._transport.get(path, params=params)
        items = response.get(response_key, [])
        return [model.model_validate(item) for item in items]

    def _get(self, path: str, model: type[T]) -> T:
        """Get a single resource.

        Args:
            path: API path.
            model: Pydantic model to parse the response into.

        Returns:
            Parsed model instance.
        """
        response = self._transport.get(path)
        return model.model_validate(response)

    def _create(
        self,
        path: str,
        data: BaseModel,
        model: type[T],
    ) -> T:
        """Create a resource.

        Args:
            path: API path.
            data: Request body as a Pydantic model.
            model: Pydantic model to parse the response into.

        Returns:
            Parsed model instance of the created resource.
        """
        json_data = data.model_dump(exclude_none=True)
        response = self._transport.post(path, json=json_data)
        return model.model_validate(response)

    def _update(
        self,
        path: str,
        data: BaseModel,
        model: type[T],
    ) -> T:
        """Update a resource.

        Args:
            path: API path.
            data: Request body as a Pydantic model.
            model: Pydantic model to parse the response into.

        Returns:
            Parsed model instance of the updated resource.
        """
        json_data = data.model_dump(exclude_none=True)
        response = self._transport.patch(path, json=json_data)
        return model.model_validate(response)

    def _delete(self, path: str) -> None:
        """Delete a resource.

        Args:
            path: API path.
        """
        self._transport.delete(path)

    def _action(self, path: str, model: type[T]) -> T:
        """Perform an action on a resource (e.g., restart, stop).

        Args:
            path: API path.
            model: Pydantic model to parse the response into.

        Returns:
            Parsed model instance.
        """
        response = self._transport.patch(path, json={})
        return model.model_validate(response)
