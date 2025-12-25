"""Users resource for Harvest API."""

from asana_tracker.harvest.models.users import (
    CreateUser,
    UpdateUser,
    User,
    UserFilters,
)
from asana_tracker.harvest.resources.base import BaseResource


class UsersResource(BaseResource):
    """Resource for managing Harvest users."""

    def get_all(self, filters: UserFilters | None = None) -> list[User]:
        """Get all users.

        Args:
            filters: Optional filters for the query.

        Returns:
            List of users.
        """
        params = self._build_params(filters)
        return self._list("/users", "users", User, params)

    def me(self) -> User:
        """Get the currently authenticated user.

        Returns:
            The current user.
        """
        return self._get("/users/me", User)

    def get(self, user_id: int) -> User:
        """Get a specific user.

        Args:
            user_id: The user ID.

        Returns:
            The user.
        """
        return self._get(f"/users/{user_id}", User)

    def create(self, data: CreateUser) -> User:
        """Create a new user.

        Args:
            data: The user data.

        Returns:
            The created user.
        """
        return self._create("/users", data, User)

    def update(self, user_id: int, data: UpdateUser) -> User:
        """Update a user.

        Args:
            user_id: The user ID.
            data: The updated user data.

        Returns:
            The updated user.
        """
        return self._update(f"/users/{user_id}", data, User)

    def delete(self, user_id: int) -> None:
        """Delete a user.

        Note: Only possible if the user has no time entries or expenses.

        Args:
            user_id: The user ID.
        """
        self._delete(f"/users/{user_id}")
