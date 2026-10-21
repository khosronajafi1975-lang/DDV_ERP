# -*- coding: utf-8 -*-
"""
DDV_ERP - Master Settings Aggregator
File: config/settings.py
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from config.application import ApplicationConfig, application_config
from config.database import DatabaseConfig, database_config
from config.logging import LoggingConfig, logging_config
from config.security import SecurityConfig, security_config
from config.paths import Paths, paths
from config.constants import Constants, constants


class Settings(BaseSettings):
    """تجمیع‌کننده تنظیمات ماژولار ERP"""
    app: ApplicationConfig = application_config
    db: DatabaseConfig = database_config
    logging: LoggingConfig = logging_config
    security: SecurityConfig = security_config
    paths: Paths = paths
    constants: Constants = constants

    model_config = SettingsConfigDict(
        env_prefix="DDV_",
        extra="ignore"
    )


settings = Settings()
