# -*- coding: utf-8 -*-
"""Application Level Settings - DDV ERP."""

from __future__ import annotations

import secrets

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.environment import EnvironmentType, get_environment
from config.exceptions import MissingConfigurationError

__all__ = ["ApplicationConfig", "application_config"]


class ApplicationConfig(BaseSettings):
    """Core application runtime configurations."""

    model_config = SettingsConfigDict(
        env_prefix="DDV_APP_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="DDV ERP Enterprise", description="Application Title")
    app_slug: str = Field(default="ddv-erp", description="Slug Identifier")
    debug: bool = Field(
        default_factory=lambda: get_environment() is not EnvironmentType.PRODUCTION,
        description="Enable verbose diagnostics (never in production).",
    )
    secret_key: str = Field(
        default="",
        description="Signing key for tokens/sessions. Mandatory in production.",
    )
    api_base_url: str = Field(default="http://localhost:8000")
    request_timeout_seconds: int = Field(default=30)

    @model_validator(mode="after")
    def _guard_secret_key(self) -> "ApplicationConfig":
        """کلید امضای نشست در محیط عملیاتی باید صریحاً تنظیم شده باشد.

        در محیط توسعه، اگر کلیدی داده نشده باشد، یک کلید موقت و تصادفی
        ساخته می‌شود. رفتار قبلی (کلید ثابت و عمومی
        ``ddv-erp-insecure-dev-secret-key-change-in-prod``) یک آسیب‌پذیری
        بود، زیرا در صورت تنظیم نشدن متغیر محیطی، توکن‌ها با کلیدی قابل
        حدس امضا می‌شدند.
        """
        if self.secret_key.strip():
            return self

        if get_environment().is_production:
            raise MissingConfigurationError(
                "DDV_APP_SECRET_KEY در محیط عملیاتی الزامی است. "
                "بدون آن، سامانه اجرا نمی‌شود."
            )

        self.secret_key = secrets.token_urlsafe(48)
        return self


application_config = ApplicationConfig()
