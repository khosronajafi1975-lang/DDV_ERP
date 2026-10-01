"""
Database Engine Management Module.
"""

from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

try:
    from config.database import database_config
except ImportError:
    from DDV_ERP.config.database import database_config


def create_database_engine() -> Engine:
    """Creates database engine using application database configuration."""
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
    """Cached accessor for database engine."""
    return create_database_engine()
