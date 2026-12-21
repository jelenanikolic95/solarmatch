from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from redis import Redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.redis import get_redis
from app.db.session import get_db
from app.models import User, UserRole
from app.services import sessions

DbSession = Annotated[Session, Depends(get_db)]
RedisClient = Annotated[Redis, Depends(get_redis)]


def access_token_from(request: Request) -> str | None:
    token = request.cookies.get(settings.access_cookie_name)
    if token:
        return token
    scheme, _, value = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() != "bearer":
        return None
    return value.strip() or None


def get_current_user(request: Request, db: DbSession, r: RedisClient) -> User:
    token = access_token_from(request)
    user_id = sessions.read(r, token) if token else None
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(role: UserRole):

    def checker(user: CurrentUser) -> User:
        if user.role != role:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Only {role.value}s can do this")
        return user

    return checker


Homeowner = Annotated[User, Depends(require_role(UserRole.HOMEOWNER))]
Installer = Annotated[User, Depends(require_role(UserRole.INSTALLER))]
