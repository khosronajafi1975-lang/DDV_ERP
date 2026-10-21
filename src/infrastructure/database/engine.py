"""Database engine management.

This module is the single place where a SQLAlchemy engine is created.  The
engine is cached, so the whole application shares one connection pool.
"""

from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

try:
    from config.database import database_config
except ImportError:  # pragma: no cover - مسیر نصب‌شدهٔ بسته
    from DDV_ERP.config.database import database_config  # type: ignore[no-redef]


def create_database_engine() -> Engine:
    """Create a database engine using the application database configuration."""
    return create_engine(
        database_config.sync_url,
        echo=database_config.echo_queries,
        pool_size=database_config.pool_size,
        max_overflow=database_config.max_overflow,
        pool_timeout=database_config.pool_timeout,
        pool_recycle=database_config.pool_recycle,
    )


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return the cached application engine."""
    return create_database_engine()


__all__ = ["create_database_engine", "get_engine"]
