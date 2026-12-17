from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from alembic import command
from alembic.config import Config
from redis import Redis
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import User, UserRole
from tests.support import make_user

if TYPE_CHECKING:
    from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "migrations"))
    cfg.set_main_option("sqlalchemy.url", settings.test_database_url)
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")

    eng = create_engine(settings.test_database_url)
    yield eng
    eng.dispose()


@pytest.fixture
def db(engine: Engine) -> Iterator[Session]:
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def redis() -> Iterator[Redis]:
    from tests.support import TEST_REDIS

    TEST_REDIS.flushdb()
    yield TEST_REDIS


@pytest.fixture
def client(db: Session, redis: Redis, monkeypatch: pytest.MonkeyPatch) -> Iterator["TestClient"]:
    from fastapi.testclient import TestClient

    from app.core.redis import get_redis
    from app.db.session import get_db
    from app.main import app

    monkeypatch.setattr(settings, "cookie_secure", False)
    monkeypatch.setattr(settings, "bcrypt_rounds", 4)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_redis] = lambda: redis
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def homeowner(db: Session) -> User:
    return make_user(db, "home@example.com", UserRole.HOMEOWNER)


@pytest.fixture
def other_homeowner(db: Session) -> User:
    return make_user(db, "other-home@example.com", UserRole.HOMEOWNER)


@pytest.fixture
def installer(db: Session) -> User:
    return make_user(db, "installer@example.com", UserRole.INSTALLER)


@pytest.fixture
def other_installer(db: Session) -> User:
    return make_user(db, "other-installer@example.com", UserRole.INSTALLER)
