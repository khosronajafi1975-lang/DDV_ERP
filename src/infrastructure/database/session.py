"""
Database Session Management and Unit of Work Governance
"""

from contextlib import contextmanager
from typing import Generator, Optional
from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker, Session, scoped_session
from src.infrastructure.database.engine import get_engine

class DatabaseSessionManager:
    def __init__(self, engine: Optional[Engine] = None):
        self._engine = engine or get_engine()
        self._session_factory = sessionmaker(
            bind=self._engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
            class_=Session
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
    manager = get_session_manager()
    with manager.session_scope() as session:
        yield session

# Standard module-level alias for session_scope
session_scope = get_session
