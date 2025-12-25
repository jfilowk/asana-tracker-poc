"""Users resource for Asana API."""

from typing import Any

from asana_tracker.asana.models.users import User, UserFilters
from asana_tracker.asana.resources.base import BaseResource


class UsersResource(BaseResource):
    """Resource for managing Asana users."""

    DEFAULT_OPT_FIELDS = ["name", "email", "photo", "workspaces", "workspaces.name"]

    def me(self) -> User:
        """Get the currently authenticated user.

        Returns:
            The current user.
        """
        api = self._transport.users_api()
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(api.get_user, "me", opts)
        return self._parse_response(result, User)

    def get(self, user_gid: str) -> User:
        """Get a specific user.

        Args:
            user_gid: The user GID or email.

        Returns:
            The user.
        """
        api = self._transport.users_api()
        opts = self._build_opts()

        result: dict[str, Any] = self._transport.call(api.get_user, user_gid, opts)
        return self._parse_response(result, User)

    def get_all(self, filters: UserFilters | None = None) -> list[User]:
        """Get all users.

        Note: Requires either workspace or team filter.

        Args:
            filters: Filters including workspace or team GID.

        Returns:
            List of users.
        """
        api = self._transport.users_api()
        opts = self._build_opts(filters)

        # Use workspace or team specific endpoint
        results: list[dict[str, Any]]
        if filters and filters.workspace:
            workspace_gid = opts.pop("workspace")
            results = list(
                self._transport.call_iter(
                    api.get_users_for_workspace, workspace_gid, opts
                )
            )
        elif filters and filters.team:
            team_gid = opts.pop("team")
            results = list(
                self._transport.call_iter(api.get_users_for_team, team_gid, opts)
            )
        else:
            results = list(self._transport.call_iter(api.get_users, opts))

        return self._parse_list(results, User)
