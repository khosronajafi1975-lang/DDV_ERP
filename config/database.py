# -*- coding: utf-8 -*-
"""Database configuration module for DDV ERP.

Provides environment-aware database configuration with strict safety
checks preventing development environments from connecting to production
databases.
"""

from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.environment import DB_NAME_BY_ENVIRONMENT, EnvironmentType, get_environment
from config.exceptions import InvalidConfigurationValueError

__all__ = ["DatabaseConfig", "db_config", "database_config"]


class DatabaseConfig(BaseSettings):
    """PostgreSQL database configuration with environment-awareness."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="DDV_DB_",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    environment: EnvironmentType = Field(
        default=EnvironmentType.DEVELOPMENT,
        description="Target runtime environment: dev | test | stage | prod",
    )

    host: str = Field(default="localhost", description="PostgreSQL host")
    port: int = Field(default=5432, description="PostgreSQL port")
    user: str = Field(default="postgres", description="PostgreSQL user")
    password: str = Field(default="postgres", description="PostgreSQL password")
    name: str = Field(
        default="",
        description="Database name. If empty, automatically assigned based on environment.",
    )

    pool_size: int = Field(default=20, description="SQLAlchemy connection pool size")
    max_overflow: int = Field(default=10, description="SQLAlchemy max pool overflow")
    pool_timeout: int = Field(default=30, description="Connection pool timeout in seconds")
    pool_recycle: int = Field(default=1800, description="Connection recycle interval in seconds")

    echo: bool = Field(default=False, description="Echo SQL statements (debug)")
    echo_queries: bool = Field(default=False, description="Detailed query logging")

    @field_validator("environment", mode="before")
    @classmethod
    def _coerce_environment(cls, value: object) -> EnvironmentType:
        """پذیرش نام‌های قدیمی محیط (``development``/``production``/…)."""
        if isinstance(value, EnvironmentType):
            return value
        return EnvironmentType.from_any(str(value) if value is not None else None)

    @field_validator("name", mode="after")
    @classmethod
    def apply_default_database_name(cls, value: str, info) -> str:
        """Assign default database name if none was provided."""
        if value and value.strip():
            return value.strip()
        environment = info.data.get("environment", EnvironmentType.DEVELOPMENT)
        return DB_NAME_BY_ENVIRONMENT.get(environment, DB_NAME_BY_ENVIRONMENT[EnvironmentType.DEVELOPMENT])

    def model_post_init(self, __context) -> None:
        """Safety checks after initialization."""
        self._enforce_safety_guards()

    def _enforce_safety_guards(self) -> None:
        """Prevent development/staging environments from accidentally touching production DB."""
        db_lower = self.name.lower()
        if not self.environment.is_production and "prod" in db_lower:
            raise InvalidConfigurationValueError(
                f"[CRITICAL SAFETY GUARD] Environment is '{self.environment.value}' "
                f"but target database name '{self.name}' contains 'prod'. "
                f"Refusing to connect to prevent data corruption."
            )

    @property
    def sync_url(self) -> str:
        """Return synchronous SQLAlchemy connection URL (psycopg2)."""
        return f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

    @property
    def async_url(self) -> str:
        """Return asynchronous SQLAlchemy connection URL (asyncpg)."""
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

    @property
    def url(self) -> str:
        """Compatibility alias for consumers expecting database_config.url."""
        return self.sync_url


# Singleton configuration instance
db_config = DatabaseConfig()

# Backward compatibility alias for codebase consumers
database_config = db_config
