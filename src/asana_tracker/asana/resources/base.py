"""Base resource class for Asana API."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, TypeVar

from pydantic import BaseModel

if TYPE_CHECKING:
    from asana_tracker.asana.transport import AsanaTransport

T = TypeVar("T", bound=BaseModel)


class BaseResource:
    """Base class for API resources."""

    # Default fields to request from the API
    DEFAULT_OPT_FIELDS: list[str] = []

    def __init__(self, transport: AsanaTransport) -> None:
        """Initialize the resource.

        Args:
            transport: The transport to use for requests.
        """
        self._transport = transport

    def _build_opts(
        self,
        filters: BaseModel | None = None,
        extra_fields: list[str] | None = None,
    ) -> dict[str, Any]:
        """Build opts dict for API calls.

        Args:
            filters: Optional filters model.
            extra_fields: Additional opt_fields to include.

        Returns:
            Dictionary of options for the API call.
        """
        opts: dict[str, Any] = {}

        # Collect opt_fields
        all_fields = list(self.DEFAULT_OPT_FIELDS)
        if extra_fields:
            all_fields.extend(extra_fields)

        if filters:
            data = filters.model_dump(exclude_none=True)
            # Extract opt_fields from filters if present
            filter_fields = data.pop("opt_fields", None)
            if filter_fields:
                all_fields.extend(filter_fields)
            # Add remaining filter values to opts
            opts.update(data)

        if all_fields:
            opts["opt_fields"] = ",".join(set(all_fields))

        return opts

    def _parse_response(self, data: dict[str, Any], model: type[T]) -> T:
        """Parse API response into a Pydantic model.

        Args:
            data: The raw API response data.
            model: The Pydantic model class.

        Returns:
            Parsed model instance.
        """
        return model.model_validate(data)

    def _parse_list(self, items: list[dict[str, Any]], model: type[T]) -> list[T]:
        """Parse a list of API responses into Pydantic models.

        Args:
            items: List of raw API response data.
            model: The Pydantic model class.

        Returns:
            List of parsed model instances.
        """
        return [model.model_validate(item) for item in items]
