# D:\DDV_ERP\src\infrastructure\database\bootstrap.py

from DDV_ERP.src.infrastructure.database.registry import register_models
from DDV_ERP.src.infrastructure.database.lifecycle import DatabaseManager


def bootstrap_database() -> DatabaseManager:
    """Initializes ORM registry, executes schema DDL, and returns DatabaseManager."""
    register_models()
    db_manager = DatabaseManager()
    db_manager.init_database()
    return db_manager
