"""تجمیع‌کنندهٔ تنظیمات ماژولار سامانهٔ D.D.Vala ERP.

هر زیرسیستم تنظیمات خودش را دارد و پیشوند متغیر محیطی اختصاصی‌اش را تعریف
می‌کند (``DDV_APP_``، ``DDV_DB_``، ``DDV_LOG_``، ``DDV_SEC_``، ``DDV_PATH_``).
به همین دلیل، این کلاس **پیشوند بیرونی** ندارد؛ اعمال ``env_prefix="DDV_"``
روی این سطح باعث می‌شد متغیرهایی مانند ``DDV_APP_SECRET_KEY`` دوبار تفسیر
شوند.

نمونه‌های زیرسیستم‌ها با ``default_factory`` ساخته می‌شوند (نه به‌صورت
instance مشترک) تا ویرایش یک ``Settings`` روی بقیهٔ کد اثر نگذارد.
"""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.application import ApplicationConfig
from config.constants import Constants
from config.database import DatabaseConfig
from config.logging import LoggingConfig
from config.paths import Paths
from config.security import SecurityConfig

__all__ = ["Settings", "settings"]


class Settings(BaseSettings):
    """تجمیع تنظیمات همهٔ زیرسیستم‌های سامانه."""

    model_config = SettingsConfigDict(
        extra="ignore",
        arbitrary_types_allowed=True,
    )

    app: ApplicationConfig = Field(default_factory=ApplicationConfig)
    db: DatabaseConfig = Field(default_factory=DatabaseConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    paths: Paths = Field(default_factory=Paths)
    constants: Constants = Field(default_factory=Constants)


settings = Settings()
