"""User sync service for Asana/Harvest integration."""

from sqlmodel import Session

from asana_tracker.asana import AsanaClient
from asana_tracker.asana.models import User as AsanaUser
from asana_tracker.asana.models import UserFilters
from asana_tracker.harvest import HarvestClient
from asana_tracker.harvest.models import User as HarvestUser
from asana_tracker.users.models import User, UserSyncResult
from asana_tracker.users.repository import UserRepository


class UserSyncService:
    """Service to sync users from Asana and Harvest."""

    def __init__(
        self,
        session: Session,
        asana_client: AsanaClient,
        harvest_client: HarvestClient,
    ) -> None:
        """Initialize sync service."""
        self._repository = UserRepository(session)
        self._asana_client = asana_client
        self._harvest_client = harvest_client

    def sync_all(self, workspace_gid: str | None = None) -> UserSyncResult:
        """Sync users from Asana and Harvest.

        For each Harvest user, finds matching Asana accounts by email.
        Creates/updates local users only for those with at least one Asana match.

        Args:
            workspace_gid: Optional Asana workspace GID. If None, syncs from
                          all workspaces the authenticated user has access to.

        Returns:
            Sync result with counts of created, updated, skipped users.
        """
        created = 0
        updated = 0
        skipped = 0
        errors: list[str] = []

        # Get Harvest users
        harvest_users = self._harvest_client.users.get_all()

        # Get Asana users grouped by email
        asana_users_by_email = self._get_asana_users_by_email(workspace_gid)

        for harvest_user in harvest_users:
            try:
                result = self._sync_harvest_user(harvest_user, asana_users_by_email)
                if result == "created":
                    created += 1
                elif result == "updated":
                    updated += 1
                else:
                    skipped += 1
            except Exception as e:
                errors.append(f"Failed to sync {harvest_user.email}: {e}")

        return UserSyncResult(
            created=created,
            updated=updated,
            skipped=skipped,
            errors=errors,
        )

    def _get_asana_users_by_email(
        self, workspace_gid: str | None
    ) -> dict[str, list[AsanaUser]]:
        """Get all Asana users grouped by email.

        Args:
            workspace_gid: Optional workspace to filter by.

        Returns:
            Dict mapping email to list of AsanaUser objects (with workspace info).
        """
        result: dict[str, list[AsanaUser]] = {}

        # Get workspaces to query
        if workspace_gid:
            workspace_gids = [workspace_gid]
        else:
            me = self._asana_client.users.me()
            workspace_gids = [ws.gid for ws in me.workspaces]

        # Fetch users from each workspace
        for ws_gid in workspace_gids:
            filters = UserFilters(workspace=ws_gid)
            users = self._asana_client.users.get_all(filters)

            for user in users:
                if user.email:
                    email_lower = user.email.lower()
                    if email_lower not in result:
                        result[email_lower] = []
                    result[email_lower].append(user)

        return result

    def _sync_harvest_user(
        self,
        harvest_user: HarvestUser,
        asana_users_by_email: dict[str, list[AsanaUser]],
    ) -> str:
        """Sync a single Harvest user.

        Args:
            harvest_user: The Harvest user to sync.
            asana_users_by_email: Asana users grouped by email.

        Returns:
            'created', 'updated', or 'skipped'.
        """
        # Find matching Asana accounts
        harvest_email = harvest_user.email.lower()
        matching_asana_users = asana_users_by_email.get(harvest_email, [])

        if not matching_asana_users:
            # No Asana account found, skip this user
            return "skipped"

        # Check if user already exists
        existing_user = self._repository.get_by_harvest_id(harvest_user.id)

        if existing_user:
            # Update existing user
            existing_user.name = self._build_name(harvest_user)
            existing_user.email = harvest_user.email
            self._repository.update(existing_user)

            # Update Asana accounts
            self._repository.remove_asana_accounts_for_user(existing_user)
            self._add_asana_accounts(existing_user, matching_asana_users)

            return "updated"
        else:
            # Create new user
            user = self._repository.create(
                email=harvest_user.email,
                name=self._build_name(harvest_user),
                harvest_id=harvest_user.id,
            )
            self._add_asana_accounts(user, matching_asana_users)

            return "created"

    def _add_asana_accounts(
        self,
        user: User,
        asana_users: list[AsanaUser],
    ) -> None:
        """Add Asana accounts to a user.

        Args:
            user: The local user to add accounts to.
            asana_users: List of Asana users to add as accounts.
        """

        seen_gids: set[str] = set()
        for asana_user in asana_users:
            # Skip duplicates
            if asana_user.gid in seen_gids:
                continue
            seen_gids.add(asana_user.gid)

            # Get workspace info from the user's workspaces
            for workspace in asana_user.workspaces:
                self._repository.add_asana_account(
                    user=user,
                    asana_gid=asana_user.gid,
                    workspace_gid=workspace.gid,
                    workspace_name=workspace.name or "",
                )
                # Only add the first workspace association per user
                break

    def _build_name(self, harvest_user: HarvestUser) -> str:
        """Build full name from Harvest user."""
        return f"{harvest_user.first_name} {harvest_user.last_name}".strip()
