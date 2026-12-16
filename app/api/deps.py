from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models import User, UserRole

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    db: DbSession,
    x_user_id: Annotated[int | None, Header()] = None,
) -> User:
    if not settings.debug:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentication is not configured")
    if x_user_id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    user = db.get(User, x_user_id)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(role: UserRole):
    def checker(user: CurrentUser) -> User:
        if user.role != role:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, f"Only {role.value}s can do this"
            )
        return user

    return checker


Homeowner = Annotated[User, Depends(require_role(UserRole.HOMEOWNER))]
Installer = Annotated[User, Depends(require_role(UserRole.INSTALLER))]
