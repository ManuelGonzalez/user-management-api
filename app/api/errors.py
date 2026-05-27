from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.users import get_user_by_email, get_user_by_username


def validate_unique_user_fields(
    db: Session,
    *,
    username: str | None,
    email: str | None,
    current_user_id: int | None = None,
) -> None:
    """Raise a 409 error when username or email already belongs to another user."""

    if username:
        existing = get_user_by_username(db, username)
        if existing and existing.id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="username already exists",
            )

    if email:
        existing = get_user_by_email(db, email)
        if existing and existing.id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="email already exists",
            )

