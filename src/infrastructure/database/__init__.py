"""Database Infrastructure Exports.

این پکیج تنها نقطهٔ ورود مجاز به زیرساخت پایگاه داده است. پیش از این،
``DatabaseManager`` و ``register_models`` در ``__init__`` منتشر نشده بودند و
``src/main.py`` در حالی که آن‌ها را import می‌کرد، با ``ImportError`` مواجه
می‌شد که در ``except Exception`` پنهان می‌شد — یعنی پایگاه داده هرگز
راه‌اندازی نمی‌شد و سامانه بی‌صدا بدون اتصال بالا می‌آمد.
"""

from src.infrastructure.database.base import (
    AuditMixin,
    Base,
    EntityBase,
    TimestampMixin,
)
from src.infrastructure.database.bootstrap import bootstrap_database
from src.infrastructure.database.lifecycle import DatabaseManager
from src.infrastructure.database.registry import (
    MissingMigrationError,
    ModelRegistrationError,
    register_models,
)
from src.infrastructure.database.session import (
    DatabaseSessionManager,
    get_session,
    get_session_manager,
    session_scope,
)

__all__ = [
    "AuditMixin",
    "Base",
    "DatabaseManager",
    "DatabaseSessionManager",
    "EntityBase",
    "MissingMigrationError",
    "ModelRegistrationError",
    "TimestampMixin",
    "bootstrap_database",
    "get_session",
    "get_session_manager",
    "register_models",
    "session_scope",
]
