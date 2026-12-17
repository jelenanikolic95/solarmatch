
import bcrypt

from app.core.config import settings


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=settings.bcrypt_rounds)
    return bcrypt.hashpw(password.encode(), salt).decode()


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), password_hash.encode())
    except ValueError:
        return False


_DUMMY_HASH = bcrypt.hashpw(b"no such user", bcrypt.gensalt(rounds=settings.bcrypt_rounds)).decode()


def spend_password_check_time(password: str) -> None:
    verify_password(password, _DUMMY_HASH)
