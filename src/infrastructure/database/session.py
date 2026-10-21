"""
Database Session Management and Unit of Work Governance
DDV_ERP Infrastructure Layer

این ماژول **تنها** مالک Engine و SessionFactory لایهٔ دیتابیس است.

پیش از این، در همین فایل یک ``async_engine`` در **زمان import** ساخته می‌شد.
این کار سه ایراد داشت:

* هر فرایندی که این ماژول را import می‌کرد (حتی تست‌ها و ابزارهای CLI) به
  بستهٔ ``asyncpg`` نیاز داشت، در حالی که هیچ کدی در سامانه از آن استفاده
  نمی‌کرد؛
* یک connection pool اضافی ساخته می‌شد که هرگز بسته نمی‌شد؛
* شکست در ساخت engine باعث می‌شد کل ماژول و در نتیجه کل برنامه از کار بیفتد.

اکنون موتور async حذف شده است. اگر در آینده به دسترسی async نیاز شد، باید
به‌صورت **lazy** (ساخت در اولین استفاده) و در یک ماژول مستقل
``src/infrastructure/database/async_session.py`` پیاده‌سازی شود.
"""

from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import Engine
from sqlalchemy.orm import Session, scoped_session, sessionmaker

from src.infrastructure.database.engine import get_engine

# ---------------------------------------------------------------------------
# Sync Engine & Session Factory (تنها موتور لایهٔ دیتابیس)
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

    def __init__(self, engine: Engine | None = None):
        """Bind the manager to an engine (default: the application engine)."""
        self._engine = engine or sync_engine
        self._session_factory = (
            SyncSessionLocal
            if engine is None
            else sessionmaker(
                bind=self._engine,
                autoflush=False,
                autocommit=False,
                expire_on_commit=False,
                class_=Session,
            )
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


_session_manager_instance: DatabaseSessionManager | None = None


def get_session_manager(engine: Engine | None = None) -> DatabaseSessionManager:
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
