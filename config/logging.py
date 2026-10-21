# -*- coding: utf-8 -*-
"""Logging Configuration Module - DDV ERP.

Synchronized with centralized storage paths.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.paths import paths

__all__ = ["LoggingConfig", "logging_config"]


class LoggingConfig(BaseSettings):
    """Logging subsystem configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DDV_LOG_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    level: str = Field(default="INFO", description="Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL")
    log_to_file: bool = True
    log_to_console: bool = True
    log_dir: Path = Field(default_factory=lambda: paths.logs_dir)
    log_filename: str = "ddv_erp.log"
    max_bytes: int = Field(default=10 * 1024 * 1024, description="10 MB")
    backup_count: int = Field(default=5)
    log_format: str = Field(
        default="%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d): %(message)s"
    )


logging_config = LoggingConfig()
