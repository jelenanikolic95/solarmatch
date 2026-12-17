from fastapi import APIRouter, Request, Response, status
from fastapi.responses import JSONResponse

from app.api.deps import DbSession, RedisClient
from app.core.config import settings
from app.models import User
from app.schemas.auth import LoginIn, RegisterIn
from app.schemas.user import UserOut
from app.services import auth as auth_service
from app.services import sessions

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_PATH = f"{settings.api_prefix}/auth"


def set_session_cookies(response: Response, pair: sessions.TokenPair) -> None:
    common = {"httponly": True, "secure": settings.cookie_secure, "samesite": "lax"}
    response.set_cookie(
        settings.access_cookie_name, pair.access, max_age=settings.access_token_ttl_seconds,
        path=settings.api_prefix, **common,
    )
    response.set_cookie(
        settings.refresh_cookie_name, pair.refresh, max_age=settings.refresh_token_ttl_seconds,
        path=REFRESH_PATH, **common,
    )


def clear_session_cookies(response: Response) -> None:
    common = {"httponly": True, "secure": settings.cookie_secure, "samesite": "lax"}
    response.delete_cookie(settings.access_cookie_name, path=settings.api_prefix, **common)
    response.delete_cookie(settings.refresh_cookie_name, path=REFRESH_PATH, **common)


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn, response: Response, db: DbSession, r: RedisClient) -> User:
    """Create an account and log in."""
    user = auth_service.register(db, data)
    set_session_cookies(response, sessions.create(r, user.id))
    return user


@router.post("/login", response_model=UserOut)
def login(data: LoginIn, response: Response, db: DbSession, r: RedisClient) -> User:
    """Log in. Ends the user's previous session, if any."""
    user = auth_service.authenticate(db, data)
    set_session_cookies(response, sessions.create(r, user.id))
    return user


@router.post("/refresh", response_model=UserOut, responses={401: {"description": "Session expired"}})
def refresh(request: Request, response: Response, db: DbSession, r: RedisClient):
    """Swap the refresh cookie for a new access + refresh pair."""
    token = request.cookies.get(settings.refresh_cookie_name)
    rotated = sessions.rotate(r, token) if token else None
    user = db.get(User, rotated[0]) if rotated else None
    if rotated is None or user is None:
        if rotated:
            sessions.revoke_user(r, rotated[0])  
        expired = JSONResponse(
            {"detail": "Session expired, please log in again"},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
        clear_session_cookies(expired)  
        return expired
    set_session_cookies(response, rotated[1])
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, r: RedisClient) -> Response:
    """End the session. Works without a valid token: an expired session can still log out
    and get rid of its cookies."""
    sessions.revoke_tokens(
        r, request.cookies.get(settings.access_cookie_name), request.cookies.get(settings.refresh_cookie_name)
    )
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    clear_session_cookies(response)
    return response
