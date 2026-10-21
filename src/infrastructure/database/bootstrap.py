"""
Database Bootstrapper - DDV ERP
Initializes and prepares the database infrastructure.
"""

from src.infrastructure.database.lifecycle import DatabaseManager
from src.infrastructure.database.registry import register_models


def bootstrap_database() -> DatabaseManager:
    """
    Registers all models, instantiates the DatabaseManager,
    and initializes tables synchronously.
    """
    register_models()
    db_manager = DatabaseManager()
    db_manager.init_database()
    return db_manager
