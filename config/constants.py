# -*- coding: utf-8 -*-
"""ثابت‌های سراسری و بی‌طرف سامانه.

این ماژول فقط ثابت‌های **زیرساختی و بی‌طرف** را نگه می‌دارد. ثابت‌های
کسب‌وکاری (مالی، عملیاتی، گمرکی) طبق ``config/README.md`` در این لایه
مجاز نیستند و باید در Master Data نگهداری شوند.
"""

from __future__ import annotations

from typing import Final

__all__ = ["Constants", "constants"]


class Constants:
    """ثابت‌های سراسری سامانه."""

    APP_NAME: Final[str] = "D.D.Vala ERP"
    APP_CODE: Final[str] = "DDV_ERP"
    DEFAULT_CHARSET: Final[str] = "utf-8"
    DEFAULT_TIMEZONE: Final[str] = "Asia/Tehran"


constants = Constants()
