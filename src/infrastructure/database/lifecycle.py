"""Database lifecycle management.

Alembic is the **single** schema authority of DDV ERP (rule R1).  This module
therefore never creates, alters or drops a table.  It only verifies that

* the database server is reachable, and
* the applied migration revision matches the revision files of the code base.

Use ``alembic upgrade head`` to change the schema.
"""

from __future__ import annotations

import logging

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from src.infrastructure.database.engine import get_engine
from src.infrastructure.database.schema_audit import project_root

logger = logging.getLogger("DDV_ERP.Infrastructure")


class DatabaseNotInitializedError(RuntimeError):
    """Raised when the database schema is not migrated up to the code base."""


class DatabaseManager:
    """Verifies the state of the database connection and of the schema."""

    def __init__(self, engine: Engine | None = None) -> None:
        """Bind the manager to the application engine (the single engine)."""
        self.engine = engine or get_engine()

    # ------------------------------------------------------------------
    # Connectivity
    # ------------------------------------------------------------------
    def check_connection(self) -> None:
        """Verify that the database answers a trivial query."""
        with self.engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("Database connection verified.")

    # ------------------------------------------------------------------
    # Migration state
    # ------------------------------------------------------------------
    @staticmethod
    def head_revision() -> str | None:
        """Return the head revision declared by the Alembic revision files."""
        config = Config()
        config.set_main_option("script_location", str(project_root() / "alembic"))
        script = ScriptDirectory.from_config(config)
        return script.get_current_head()

    def current_revision(self) -> str | None:
        """Return the revision currently applied to the database."""
        with self.engine.connect() as connection:
            result = connection.execute(text("SELECT version_num FROM alembic_version")).first()
        return result[0] if result else None

    def check_migrations(self) -> str:
        """Verify that the database schema matches the code base.

        Returns:
            The revision that is currently applied.

        Raises:
            DatabaseNotInitializedError: when the database has never been
                migrated or is behind the revision files of the code base.
        """
        applied = self.current_revision()
        head = self.head_revision()

        if applied is None:
            raise DatabaseNotInitializedError(
                "پایگاه داده هنوز مهاجرت نشده است. دستور «alembic upgrade head» را اجرا کنید."
            )
        if head is not None and applied != head:
            raise DatabaseNotInitializedError(
                f"نسخهٔ اعمال‌شدهٔ پایگاه داده ({applied}) با نسخهٔ کد ({head}) "
                "هم‌خوانی ندارد. دستور «alembic upgrade head» را اجرا کنید."
            )
        logger.info("Database schema is up to date (revision %s).", applied)
        return applied

    # ------------------------------------------------------------------
    # Compatibility entry point
    # ------------------------------------------------------------------
    def init_database(self) -> None:
        """Verify connectivity and migration state.

        This method used to create the schema with ``metadata.create_all``,
        which competed with Alembic.  It now performs a read-only check and
        never modifies the database.
        """
        self.check_connection()
        self.check_migrations()

    def get_session(self) -> Session:
        """Return a new database session bound to the application engine."""
        return Session(self.engine)


__all__ = [
    "DatabaseManager",
    "DatabaseNotInitializedError",
]
