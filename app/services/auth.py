from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, spend_password_check_time, verify_password
from app.models import User
from app.schemas.auth import LoginIn, RegisterIn, normalize_email
from app.services.errors import ConflictError, ServiceError


class InvalidCredentials(ServiceError):
    status_code = 401

    def __init__(self) -> None:
        super().__init__("Wrong email or password")


def register(db: Session, data: RegisterIn) -> User:
    if db.scalar(select(User.id).where(User.email == data.email)):
        raise ConflictError("An account with this email already exists", code="email_taken")
    user = User(
        email=data.email,
        name=data.name,
        role=data.role,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError(
            "An account with this email already exists", code="email_taken"
        ) from None
    db.refresh(user)
    return user


def authenticate(db: Session, data: LoginIn) -> User:
    user = db.scalar(select(User).where(User.email == normalize_email(data.email)))
    if user is None:
        spend_password_check_time(data.password)
        raise InvalidCredentials()
    if not verify_password(data.password, user.password_hash):
        raise InvalidCredentials()
    return user
