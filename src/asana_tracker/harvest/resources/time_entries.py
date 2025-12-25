"""Time entries resource for Harvest API."""

from asana_tracker.harvest.models.time_entries import (
    CreateTimeEntry,
    TimeEntry,
    TimeEntryFilters,
    UpdateTimeEntry,
)
from asana_tracker.harvest.resources.base import BaseResource


class TimeEntriesResource(BaseResource):
    """Resource for managing Harvest time entries."""

    def get_all(self, filters: TimeEntryFilters | None = None) -> list[TimeEntry]:
        """Get all time entries.

        Args:
            filters: Optional filters for the query.

        Returns:
            List of time entries.
        """
        params = self._build_params(filters)
        return self._list("/time_entries", "time_entries", TimeEntry, params)

    def get(self, time_entry_id: int) -> TimeEntry:
        """Get a specific time entry.

        Args:
            time_entry_id: The time entry ID.

        Returns:
            The time entry.
        """
        return self._get(f"/time_entries/{time_entry_id}", TimeEntry)

    def create(self, data: CreateTimeEntry) -> TimeEntry:
        """Create a new time entry.

        Args:
            data: The time entry data.

        Returns:
            The created time entry.
        """
        return self._create("/time_entries", data, TimeEntry)

    def update(self, time_entry_id: int, data: UpdateTimeEntry) -> TimeEntry:
        """Update a time entry.

        Args:
            time_entry_id: The time entry ID.
            data: The updated time entry data.

        Returns:
            The updated time entry.
        """
        return self._update(f"/time_entries/{time_entry_id}", data, TimeEntry)

    def delete(self, time_entry_id: int) -> None:
        """Delete a time entry.

        Args:
            time_entry_id: The time entry ID.
        """
        self._delete(f"/time_entries/{time_entry_id}")

    def restart(self, time_entry_id: int) -> TimeEntry:
        """Restart a stopped time entry.

        Args:
            time_entry_id: The time entry ID.

        Returns:
            The restarted time entry.
        """
        return self._action(f"/time_entries/{time_entry_id}/restart", TimeEntry)

    def stop(self, time_entry_id: int) -> TimeEntry:
        """Stop a running time entry.

        Args:
            time_entry_id: The time entry ID.

        Returns:
            The stopped time entry.
        """
        return self._action(f"/time_entries/{time_entry_id}/stop", TimeEntry)

    def delete_external_reference(self, time_entry_id: int) -> None:
        """Delete the external reference from a time entry.

        Args:
            time_entry_id: The time entry ID.
        """
        self._delete(f"/time_entries/{time_entry_id}/external_reference")
