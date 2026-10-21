# -*- coding: utf-8 -*-
"""استثناهای پیکربندی سامانه.

پیش از این، این ماژول تعریف شده بود ولی هیچ‌جا raise نمی‌شد و
``config/database.py`` به‌جای آن ``RuntimeError`` خام پرتاب می‌کرد.
"""

from __future__ import annotations

__all__ = [
    "ConfigurationError",
    "InvalidConfigurationValueError",
    "MissingConfigurationError",
]


class ConfigurationError(Exception):
    """Base exception for configuration-related issues."""


class MissingConfigurationError(ConfigurationError):
    """Raised when a required configuration value is missing."""


class InvalidConfigurationValueError(ConfigurationError):
    """Raised when a configuration value is invalid or malformed."""
