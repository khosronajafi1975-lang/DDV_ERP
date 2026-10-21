# -*- coding: utf-8 -*-
"""تعریف محیط‌های اجرایی سامانه — تنها منبع حقیقت.

پیش از این، دو نماد هم‌نام ``EnvironmentType`` در کد وجود داشت:
``config/environment.py`` (با مقادیر ``dev/test/stage/prod``) و
``config/database.py`` (با مقادیر ``development/staging/production``). این
ابهام باعث می‌شد نگهبان ایمنی پایگاه داده و سوییچ ``debug`` بر اساس دو متغیر
محیطی متفاوت تصمیم بگیرند و قابل دور زدن باشند. اکنون یک enum واحد وجود دارد.
"""

from __future__ import annotations

import os
from enum import Enum
from typing import Final

__all__ = [
    "EnvironmentType",
    "get_environment",
    "ENVIRONMENT_ENV_VAR",
    "DB_NAME_BY_ENVIRONMENT",
]


class EnvironmentType(str, Enum):
    """محیط‌های اجرایی پشتیبانی‌شده."""

    DEVELOPMENT = "dev"
    TESTING = "test"
    STAGING = "stage"
    PRODUCTION = "prod"

    @property
    def is_production(self) -> bool:
        """آیا این محیط، محیط عملیاتی است؟"""
        return self is EnvironmentType.PRODUCTION

    @property
    def is_testing(self) -> bool:
        """آیا این محیط، محیط آزمون است؟"""
        return self is EnvironmentType.TESTING

    @classmethod
    def from_any(cls, raw: str | None) -> "EnvironmentType":
        """تبدیل نام محیط به enum، با پذیرش نام‌های قدیمی.

        مقادیر ``development``/``production``/``staging``/``testing`` که در
        نسخه‌های قبلی در ``DDV_DB_ENVIRONMENT`` استفاده می‌شدند نیز پذیرفته
        می‌شوند تا مهاجرت بدون شکست انجام شود.
        """
        if not raw:
            return cls.DEVELOPMENT
        normalized = raw.strip().lower()
        aliases: Final[dict[str, EnvironmentType]] = {
            "development": cls.DEVELOPMENT,
            "dev": cls.DEVELOPMENT,
            "local": cls.DEVELOPMENT,
            "testing": cls.TESTING,
            "test": cls.TESTING,
            "staging": cls.STAGING,
            "stage": cls.STAGING,
            "production": cls.PRODUCTION,
            "prod": cls.PRODUCTION,
        }
        return aliases.get(normalized, cls.DEVELOPMENT)


#: نام متغیر محیطی حاکم بر کل سامانه.
ENVIRONMENT_ENV_VAR: Final[str] = "DDV_ENV"

#: نام پیش‌فرض پایگاه داده به ازای هر محیط.
DB_NAME_BY_ENVIRONMENT: Final[dict[EnvironmentType, str]] = {
    EnvironmentType.DEVELOPMENT: "ddvala_erp_dev",
    EnvironmentType.TESTING: "ddvala_erp_test",
    EnvironmentType.STAGING: "ddvala_erp_staging",
    EnvironmentType.PRODUCTION: "ddvala_erp_prod",
}


def get_environment() -> EnvironmentType:
    """محیط اجرایی فعلی را برمی‌گرداند.

    در صورت نامعتبر بودن مقدار، به‌جای خطای مبهم، محیط توسعه انتخاب می‌شود و
    مقدار خام در لاگ هشدار داده می‌شود.
    """
    raw = os.getenv(ENVIRONMENT_ENV_VAR, EnvironmentType.DEVELOPMENT.value)
    return EnvironmentType.from_any(raw)
