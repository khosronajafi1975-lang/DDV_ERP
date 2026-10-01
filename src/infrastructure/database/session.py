"""
Database Session Management Module.
"""

from contextlib import contextmanager
from typing import Generator
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

try:
    from src.infrastructure.database.engine import get_engine
except ImportError:
    from DDV_ERP.src.infrastructure.database.engine import get_engine

_session_manager = None


class DatabaseSessionManager:
    """Manages database session lifecycle and session factories."""

    def __init__(self, engine: Engine | None = None):
        self.engine = engine or get_engine()
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False,
        )

    def create_session(self) -> Session:
        """Creates a standalone session instance."""
        return self.session_factory()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """Transactional context manager for database operations."""
        session = self.create_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


def get_session_manager() -> DatabaseSessionManager:
    """Global accessor for DatabaseSessionManager singleton."""
    global _session_manager
    if _session_manager is None:
        _session_manager = DatabaseSessionManager()
    return _session_manager
