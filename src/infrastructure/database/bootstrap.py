"""Database bootstrapper.

Registers every ORM module and verifies that the database is reachable and
migrated. **No table is ever created here**: Alembic owns the schema.
"""

from __future__ import annotations

from src.infrastructure.database.lifecycle import DatabaseManager
from src.infrastructure.database.registry import register_models


def bootstrap_database(*, verify_schema: bool = True) -> DatabaseManager:
    """Register the ORM models and verify the database state.

    Args:
        verify_schema: when ``True`` (default) the connectivity and the
            migration state are verified.
    """
    # در زمان اجرای برنامه، ممیزی را برابر با وضعیتِ verify_schema قرار می‌دهیم
    register_models(verify_migrations=verify_schema)
    
    manager = DatabaseManager()
    if verify_schema:
        manager.init_database()
    return manager


__all__ = ["bootstrap_database"]
