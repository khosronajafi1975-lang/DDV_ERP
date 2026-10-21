"""Public façade of the database session layer.

This module exists as the stable, documented import path for consumers that
prefer the ``session_manager`` name.  The implementation lives in
:mod:`src.infrastructure.database.session`, which is the single owner of the
engine and of the session factory.

Example:
    >>> from src.infrastructure.database.session_manager import session_scope
    >>> with session_scope() as session:  # doctest: +SKIP
    ...     ...
"""

from src.infrastructure.database.session import (
    DatabaseSessionManager,
    get_session,
    get_session_manager,
    session_scope,
)

__all__ = [
    "DatabaseSessionManager",
    "get_session",
    "get_session_manager",
    "session_scope",
]
