# -*- coding: utf-8 -*-
"""Backward Compatibility Proxy for Database Session Management"""
from src.infrastructure.database.session import (
    DatabaseSessionManager,
    get_session_manager,
    get_session,
    session_scope,
)

__all__ = [
    "DatabaseSessionManager",
    "get_session_manager",
    "get_session",
    "session_scope",
]
