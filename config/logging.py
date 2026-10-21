"""
Logging Configuration Module - DDV ERP
Synchronized with centralized storage paths.
"""

from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings

from config.paths import paths


class LoggingConfig(BaseSettings):
    """Logging subsystem configuration."""

    level: str = Field(default="INFO", description="Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL")
    log_to_file: bool = Field(default=True)
    log_to_console: bool = Field(default=True)
    log_dir: Path = Field(default_factory=lambda: paths.logs_dir)
    log_filename: str = Field(default="ddv_erp.log")
    max_bytes: int = Field(default=10 * 1024 * 1024)  # 10 MB
    backup_count: int = Field(default=5)
    log_format: str = Field(
        default="%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d): %(message)s"
    )

    class Config:
        env_prefix = "DDV_LOG_"
        case_sensitive = False
        extra = "ignore"


logging_config = LoggingConfig()
