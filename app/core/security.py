"""Passwords: only a bcrypt hash is stored, never the password itself."""

import bcrypt

from app.core.config import settings


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=settings.bcrypt_rounds)
    return bcrypt.hashpw(password.encode(), salt).decode()


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), password_hash.encode())
    except ValueError:
        # Not a bcrypt hash (e.g. an account that never had a password) or a password
        # over bcrypt's 72-byte limit: either way, it doesn't match.
        return False


# Checked against when the email is unknown, so a login for a missing account takes as
# long as one with a wrong password. Otherwise response time would reveal which emails exist.
_DUMMY_HASH = bcrypt.hashpw(b"no such user", bcrypt.gensalt(rounds=settings.bcrypt_rounds)).decode()


def spend_password_check_time(password: str) -> None:
    verify_password(password, _DUMMY_HASH)
