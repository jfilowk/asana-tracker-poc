"""User API endpoints."""

from fastapi import APIRouter, HTTPException, Query, status

from asana_tracker.asana import AsanaClientDep
from asana_tracker.database import SessionDep
from asana_tracker.harvest import HarvestClientDep
from asana_tracker.users.models import (
    AsanaAccountResponse,
    User,
    UserResponse,
    UsersResponse,
    UserSyncResult,
)
from asana_tracker.users.repository import UserRepository
from asana_tracker.users.services import UserSyncService

router = APIRouter(prefix="/users", tags=["users"])


def _user_to_response(user: User) -> UserResponse:
    """Convert User model to response."""

    return UserResponse(
        id=user.id,
        email=user.email,
        secondary_emails=user.secondary_emails,
        name=user.name,
        harvest_id=user.harvest_id,
        asana_accounts=[
            AsanaAccountResponse(
                id=acc.id,
                asana_gid=acc.asana_gid,
                workspace_gid=acc.workspace_gid,
                workspace_name=acc.workspace_name,
            )
            for acc in user.asana_accounts
        ],
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.get("", response_model=UsersResponse)
async def list_users(session: SessionDep) -> UsersResponse:
    """Get all users."""
    repository = UserRepository(session)
    users = repository.get_all()
    return UsersResponse(
        users=[_user_to_response(u) for u in users],
        count=len(users),
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, session: SessionDep) -> UserResponse:
    """Get a specific user by ID."""
    repository = UserRepository(session)
    user = repository.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    return _user_to_response(user)


@router.post("/sync", response_model=UserSyncResult)
async def sync_users(
    session: SessionDep,
    asana_client: AsanaClientDep,
    harvest_client: HarvestClientDep,
    workspace_gid: str | None = Query(None, description="Asana workspace GID"),
) -> UserSyncResult:
    """Sync users from Asana and Harvest.

    Creates or updates local users for Harvest accounts that have
    matching Asana accounts (matched by email).
    """
    service = UserSyncService(session, asana_client, harvest_client)
    return service.sync_all(workspace_gid)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, session: SessionDep) -> None:
    """Delete a user."""
    repository = UserRepository(session)
    user = repository.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    repository.delete(user)
