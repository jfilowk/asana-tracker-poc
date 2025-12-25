"""User repository for database operations."""

from datetime import UTC, datetime

from sqlmodel import Session, select

from asana_tracker.users.models import User, UserAsanaAccount


class UserRepository:
    """Repository for User CRUD operations."""

    def __init__(self, session: Session) -> None:
        """Initialize repository with database session."""
        self._session = session

    def get_all(self) -> list[User]:
        """Get all users."""
        statement = select(User).order_by(User.name)
        return list(self._session.exec(statement).all())

    def get_by_id(self, user_id: int) -> User | None:
        """Get user by ID."""
        return self._session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        """Get user by primary email."""
        statement = select(User).where(User.email == email)
        return self._session.exec(statement).first()

    def find_by_any_email(self, email: str) -> User | None:
        """Find user where email matches primary or any secondary.

        Args:
            email: Email to search for.

        Returns:
            User if found, None otherwise.
        """
        # First check primary email
        user = self.get_by_email(email)
        if user:
            return user

        # Then check secondary emails by iterating all users
        # This is simple and portable across all SQL dialects
        email_lower = email.lower()
        for user in self.get_all():
            if email_lower in [e.lower() for e in user.secondary_emails]:
                return user

        return None

    def get_by_harvest_id(self, harvest_id: int) -> User | None:
        """Get user by Harvest ID."""
        statement = select(User).where(User.harvest_id == harvest_id)
        return self._session.exec(statement).first()

    def create(
        self,
        email: str,
        name: str,
        harvest_id: int,
        secondary_emails: list[str] | None = None,
    ) -> User:
        """Create a new user."""
        user = User(
            email=email,
            name=name,
            harvest_id=harvest_id,
            secondary_emails=secondary_emails or [],
        )
        self._session.add(user)
        self._session.commit()
        self._session.refresh(user)
        return user

    def update(self, user: User) -> User:
        """Update an existing user."""
        user.updated_at = datetime.now(UTC)
        self._session.add(user)
        self._session.commit()
        self._session.refresh(user)
        return user

    def delete(self, user: User) -> None:
        """Delete a user and their Asana accounts."""
        # Delete associated Asana accounts first
        for account in user.asana_accounts:
            self._session.delete(account)
        self._session.delete(user)
        self._session.commit()

    def add_asana_account(
        self,
        user: User,
        asana_gid: str,
        workspace_gid: str,
        workspace_name: str,
    ) -> UserAsanaAccount:
        """Add an Asana account to a user."""
        account = UserAsanaAccount(
            user_id=user.id,
            asana_gid=asana_gid,
            workspace_gid=workspace_gid,
            workspace_name=workspace_name,
        )
        self._session.add(account)
        self._session.commit()
        self._session.refresh(account)
        return account

    def get_asana_account_by_gid(self, asana_gid: str) -> UserAsanaAccount | None:
        """Get Asana account by GID."""
        statement = select(UserAsanaAccount).where(
            UserAsanaAccount.asana_gid == asana_gid
        )
        return self._session.exec(statement).first()

    def remove_asana_accounts_for_user(self, user: User) -> None:
        """Remove all Asana accounts for a user."""
        for account in user.asana_accounts:
            self._session.delete(account)
        self._session.commit()
