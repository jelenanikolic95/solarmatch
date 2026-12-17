from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.models import User
from app.schemas.user import UserOut

router = APIRouter(tags=["users"])


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user
