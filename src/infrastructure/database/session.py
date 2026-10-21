"""
Database Session Management and Unit of Work Governance
DDV_ERP Infrastructure Layer
"""

from contextlib import asynccontextmanager, contextmanager
from typing import AsyncGenerator, Generator, Optional

from sqlalchemy import Engine
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session, scoped_session, sessionmaker

from src.infrastructure.database.engine import get_engine

try:
    from config.database import database_config
except ImportError:
    from DDV_ERP.config.database import database_config

# ---------------------------------------------------------------------------
# Sync Engine & Session Factory (Legacy & Current Production Compatible)
# ---------------------------------------------------------------------------
sync_engine: Engine = get_engine()

SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session,
)


class DatabaseSessionManager:
    """Manages thread-local scoped sessions for PySide6 workers and CLI tasks."""

    def __init__(self, engine: Optional[Engine] = None):
        self._engine = engine or sync_engine
        self._session_factory = sessionmaker(
            bind=self._engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
            class_=Session,
        )
        self._scoped_session = scoped_session(self._session_factory)

    @property
    def session_factory(self) -> sessionmaker[Session]:
        return self._session_factory

    def get_scoped_session(self) -> Session:
        return self._scoped_session()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        session: Session = self._scoped_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
            self._scoped_session.remove()

    def remove(self) -> None:
        self._scoped_session.remove()


_session_manager_instance: Optional[DatabaseSessionManager] = None


def get_session_manager(engine: Optional[Engine] = None) -> DatabaseSessionManager:
    global _session_manager_instance
    if _session_manager_instance is None:
        _session_manager_instance = DatabaseSessionManager(engine)
    return _session_manager_instance


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """Standard context manager for transactional database operations."""
    manager = get_session_manager()
    with manager.session_scope() as session:
        yield session


# Standard module-level aliases
session_scope = get_session
get_sync_session = get_session

# ---------------------------------------------------------------------------
# Async Engine & Session Factory (For Async Workers & AI Pipelines)
# ---------------------------------------------------------------------------
# Derive async URL from sync URL (e.g. postgresql:// -> postgresql+asyncpg://)
_raw_sync_url = str(database_config.sync_url)
if "+asyncpg" in _raw_sync_url:
    ASYNC_DATABASE_URL = _raw_sync_url
elif _raw_sync_url.startswith("postgresql://"):
    ASYNC_DATABASE_URL = _raw_sync_url.replace("postgresql://", "postgresql+asyncpg://", 1)
elif _raw_sync_url.startswith("postgresql+psycopg2://"):
    ASYNC_DATABASE_URL = _raw_sync_url.replace("postgresql+psycopg2://", "postgresql+asyncpg://", 1)
else:
    ASYNC_DATABASE_URL = _raw_sync_url

async_engine: AsyncEngine = create_async_engine(
    ASYNC_DATABASE_URL,
    pool_size=database_config.pool_size,
    max_overflow=database_config.max_overflow,
    pool_timeout=database_config.pool_timeout,
    pool_recycle=database_config.pool_recycle,
    echo=database_config.echo_queries,
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


@asynccontextmanager
async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an asynchronous transactional database session scope."""
    session: AsyncSession = AsyncSessionLocal()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
