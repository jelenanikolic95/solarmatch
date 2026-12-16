from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.core.config import settings
from app.models import User
from app.schemas.user import UserOut

router = APIRouter(tags=["users"])


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user


@router.get("/dev/users", response_model=list[UserOut])
def dev_users(db: DbSession) -> list[User]:
    """TEMPORARY: demo users to pick from in the frontend. DEBUG mode only."""
    if not settings.debug:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return list(db.scalars(select(User).order_by(User.role, User.id)).all())
