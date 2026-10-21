# -*- coding: utf-8 -*-
"""Security configuration - DDV ERP."""

from __future__ import annotations

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.environment import get_environment
from config.exceptions import InvalidConfigurationValueError

__all__ = ["SecurityConfig", "security_config"]


class SecurityConfig(BaseSettings):
    """کنترل‌های امنیتی سامانه."""

    model_config = SettingsConfigDict(
        env_prefix="DDV_SEC_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    password_hash_algorithm: str = "bcrypt"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 480
    refresh_token_expiration_days: int = 7
    allowed_hosts: list[str] = Field(
        default_factory=lambda: ["localhost", "127.0.0.1"],
        description="Allowed hostnames. Wildcard '*' is forbidden in production.",
    )
    ssl_required: bool = False

    @model_validator(mode="after")
    def _guard_wildcard_hosts(self) -> "SecurityConfig":
        """در محیط عملیاتی، میزبان همه‌کاره (``*``) مجاز نیست."""
        if get_environment().is_production and "*" in self.allowed_hosts:
            raise InvalidConfigurationValueError(
                "DDV_SEC_ALLOWED_HOSTS نباید شامل '*' باشد در محیط عملیاتی."
            )
        return self


security_config = SecurityConfig()
