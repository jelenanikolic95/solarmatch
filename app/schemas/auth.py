from typing import Annotated

from pydantic import BaseModel, EmailStr, StringConstraints, field_validator

from app.models import UserRole

PASSWORD_MIN_LENGTH = 7
# bcrypt only looks at the first 72 bytes of a password and refuses longer ones.
PASSWORD_MAX_BYTES = 72


def password_problems(password: str) -> list[str]:
    """Rules a new password must meet. Empty list = good password."""
    problems = []
    if len(password) < PASSWORD_MIN_LENGTH:
        problems.append(f"at least {PASSWORD_MIN_LENGTH} characters")
    if not any(c.isupper() for c in password):
        problems.append("an uppercase letter")
    if not any(not c.isalnum() and not c.isspace() for c in password):
        problems.append("a symbol, e.g. ! ? # @")
    return problems


def normalize_email(email: str) -> str:
    return email.strip().lower()


class RegisterIn(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    email: EmailStr
    password: str
    role: UserRole

    @field_validator("email", mode="before")
    @classmethod
    def lowercase_email(cls, v: object) -> object:
        return normalize_email(v) if isinstance(v, str) else v

    @field_validator("password")
    @classmethod
    def strong_password(cls, v: str) -> str:
        if not v:
            raise ValueError("This field is required")
        if len(v.encode()) > PASSWORD_MAX_BYTES:
            raise ValueError(f"Password must be at most {PASSWORD_MAX_BYTES} characters")
        problems = password_problems(v)
        if problems:
            raise ValueError("Password needs " + ", ".join(problems))
        return v


class LoginIn(BaseModel):
    # No format rules here: a login with a malformed email is simply a wrong login.
    email: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=320)]
    password: Annotated[str, StringConstraints(min_length=1, max_length=200)]
