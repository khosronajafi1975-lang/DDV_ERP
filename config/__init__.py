# -*- coding: utf-8 -*-
"""نقطهٔ تجمیع پیکربندی سامانهٔ D.D.Vala ERP.

تمام تنظیمات از این نقطه قابل دسترسی هستند. پیش از این، تنها ۸ نماد
منتشر می‌شد و ماژول‌های ``features``، ``localization``، ``version``،
``exceptions`` و ``defaults`` عملاً از کل سامانه غیرقابل‌دسترس بودند.
"""

from __future__ import annotations

from config.application import ApplicationConfig, application_config
from config.constants import Constants, constants
from config.database import DatabaseConfig, db_config, database_config
from config.environment import EnvironmentType, get_environment
from config.exceptions import (
    ConfigurationError,
    InvalidConfigurationValueError,
    MissingConfigurationError,
)
from config.features import FeatureFlags, feature_flags
from config.localization import LocalizationConfig, localization_config
from config.logging import LoggingConfig, logging_config
from config.paths import Paths, paths
from config.security import SecurityConfig, security_config
from config.settings import Settings, settings
from config.version import VersionInfo, __version__, version_info

__all__ = [
    "ApplicationConfig",
    "ConfigurationError",
    "Constants",
    "DatabaseConfig",
    "EnvironmentType",
    "FeatureFlags",
    "InvalidConfigurationValueError",
    "LocalizationConfig",
    "LoggingConfig",
    "MissingConfigurationError",
    "Paths",
    "SecurityConfig",
    "Settings",
    "VersionInfo",
    "__version__",
    "application_config",
    "constants",
    "db_config",
    "database_config",
    "feature_flags",
    "get_environment",
    "localization_config",
    "logging_config",
    "paths",
    "security_config",
    "settings",
    "version_info",
]
