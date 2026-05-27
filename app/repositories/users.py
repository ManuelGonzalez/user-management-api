from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate


def get_user(db: Session, user_id: int) -> User | None:
    """Return one user by id, or None when it does not exist."""

    return db.get(User, user_id)


def get_user_by_username(db: Session, username: str) -> User | None:
    """Return one user by username."""

    return db.scalar(select(User).where(User.username == username))


def get_user_by_email(db: Session, email: str) -> User | None:
    """Return one user by email."""

    return db.scalar(select(User).where(User.email == email))


def list_users(
    db: Session,
    *,
    skip: int = 0,
    limit: int = 50,
    role: UserRole | None = None,
    active: bool | None = None,
) -> list[User]:
    """Return users using pagination and optional filters."""

    query = select(User).order_by(User.id).offset(skip).limit(limit)
    if role is not None:
        query = query.where(User.role == role)
    if active is not None:
        query = query.where(User.active == active)
    return list(db.scalars(query))


def create_user(db: Session, payload: UserCreate) -> User:
    """Persist and return a new user."""

    user = User(**payload.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user: User, payload: UserUpdate) -> User:
    """Apply a partial update to an existing user."""

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user: User) -> None:
    """Delete an existing user permanently."""

    db.delete(user)
    db.commit()

