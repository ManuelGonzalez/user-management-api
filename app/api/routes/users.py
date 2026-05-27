from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.errors import validate_unique_user_fields
from app.db.session import get_db
from app.models.user import UserRole
from app.repositories import users as user_repository
from app.schemas.errors import ErrorResponse
from app.schemas.user import UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])
DbSession = Annotated[Session, Depends(get_db)]
not_found_response = {404: {"model": ErrorResponse}}
conflict_response = {409: {"model": ErrorResponse}}


@router.post(
    "",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    responses=conflict_response,
)
def create_user(payload: UserCreate, db: DbSession) -> UserRead:
    """Create a user profile when username and email are unique."""

    validate_unique_user_fields(db, username=payload.username, email=payload.email)
    return user_repository.create_user(db, payload)


@router.get("", response_model=list[UserRead])
def list_users(
    db: DbSession,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    role: UserRole | None = None,
    active: bool | None = None,
) -> list[UserRead]:
    """List users with pagination and optional role/active filters."""

    return user_repository.list_users(db, skip=skip, limit=limit, role=role, active=active)


@router.get("/{user_id}", response_model=UserRead, responses=not_found_response)
def get_user(user_id: int, db: DbSession) -> UserRead:
    """Return one user by id."""

    user = user_repository.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")
    return user


@router.patch(
    "/{user_id}",
    response_model=UserRead,
    responses={**not_found_response, **conflict_response},
)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: DbSession,
) -> UserRead:
    """Update one or more fields for an existing user."""

    user = user_repository.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")

    validate_unique_user_fields(
        db,
        username=payload.username,
        email=payload.email,
        current_user_id=user.id,
    )
    return user_repository.update_user(db, user, payload)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, responses=not_found_response)
def delete_user(user_id: int, db: DbSession) -> Response:
    """Delete a user profile permanently."""

    user = user_repository.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")
    user_repository.delete_user(db, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
