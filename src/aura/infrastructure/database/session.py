"""Synchronous SQLAlchemy engine and session dependency."""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from aura.core.config import Settings, get_settings


def get_database_url(settings: Settings | None = None) -> URL:
    """Build a safely escaped PostgreSQL URL from typed settings."""

    db_settings = settings or get_settings()
    return URL.create(
        drivername="postgresql+psycopg",
        username=db_settings.db_user,
        password=db_settings.db_password.get_secret_value(),
        host=db_settings.db_host,
        port=db_settings.db_port,
        database=db_settings.db_name,
    )


@lru_cache
def get_engine() -> Engine:
    """Create the process-wide engine without connecting until first use."""

    return create_engine(
        get_database_url(),
        connect_args={"connect_timeout": 3},
        pool_pre_ping=True,
    )


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    """Return a reusable session factory; transaction ownership stays with services."""

    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """Yield a session for FastAPI dependencies and always close it afterward."""

    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()
