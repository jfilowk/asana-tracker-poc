"""User-related exceptions."""


class UserError(Exception):
    """Base exception for user errors."""


class UserNotFoundError(UserError):
    """User not found."""

    def __init__(self, user_id: int) -> None:
        self.user_id = user_id
        super().__init__(f"User {user_id} not found")


class UserSyncError(UserError):
    """Error during user sync."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
