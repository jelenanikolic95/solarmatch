from fastapi import APIRouter, Request, Response, status
from fastapi.responses import JSONResponse

from app.api.deps import DbSession, RedisClient
from app.core.config import settings
from app.models import User
from app.schemas.auth import LoginIn, RegisterIn
from app.schemas.user import UserOut
from app.services import auth as auth_service
from app.services import rate_limit, sessions
from app.services.auth import InvalidCredentials

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_PATH = f"{settings.api_prefix}/auth"


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def set_session_cookies(response: Response, pair: sessions.TokenPair) -> None:
    common = {"httponly": True, "secure": settings.cookie_secure, "samesite": "lax"}
    response.set_cookie(
        settings.access_cookie_name,
        pair.access,
        max_age=settings.access_token_ttl_seconds,
        path=settings.api_prefix,
        **common,
    )
    response.set_cookie(
        settings.refresh_cookie_name,
        pair.refresh,
        max_age=settings.refresh_token_ttl_seconds,
        path=REFRESH_PATH,
        **common,
    )


def clear_session_cookies(response: Response) -> None:
    common = {"httponly": True, "secure": settings.cookie_secure, "samesite": "lax"}
    response.delete_cookie(settings.access_cookie_name, path=settings.api_prefix, **common)
    response.delete_cookie(settings.refresh_cookie_name, path=REFRESH_PATH, **common)


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(
    data: RegisterIn, request: Request, response: Response, db: DbSession, r: RedisClient
) -> User:
    """Create an account and log in. At most 10 attempts per IP per hour."""
    counters = rate_limit.register_counters(client_ip(request))
    rate_limit.ensure_allowed(r, counters, "sign-up attempts")
    rate_limit.record(r, counters)
    user = auth_service.register(db, data)
    set_session_cookies(response, sessions.create(r, user.id))
    return user


@router.post("/login", response_model=UserOut)
def login(
    data: LoginIn, request: Request, response: Response, db: DbSession, r: RedisClient
) -> User:
    """Log in. Ends the user's previous session, if any.

    After 5 wrong passwords for one email from one IP, login is refused for 15 minutes
    (also: 20 per email from anywhere, 20 per IP for any email).
    """
    counters = rate_limit.login_counters(data.email, client_ip(request))
    # Checked before the password: a locked account doesn't get another guess.
    rate_limit.ensure_allowed(r, counters, "failed login attempts")
    try:
        user = auth_service.authenticate(db, data)
    except InvalidCredentials:
        rate_limit.record(r, counters)
        raise
    rate_limit.clear(r, counters[0][0])
    set_session_cookies(response, sessions.create(r, user.id))
    return user


@router.post(
    "/refresh", response_model=UserOut, responses={401: {"description": "Session expired"}}
)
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
        r,
        request.cookies.get(settings.access_cookie_name),
        request.cookies.get(settings.refresh_cookie_name),
    )
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    clear_session_cookies(response)
    return response
