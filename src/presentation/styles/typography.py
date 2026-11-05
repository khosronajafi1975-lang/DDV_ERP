# -*- coding: utf-8 -*-
"""تنظیمات تایپوگرافی و فونت‌های استاندارد سیستم DDV_ERP."""

from __future__ import annotations


class Typography:
    # فونت‌های استاندارد فارسی سازمانی
    FONT_FAMILY: str = "Vazirmatn, IRANSans, Tahoma, Segoe UI, sans-serif"

    # اندازه‌های فونت (Pixel)
    FONT_SIZE_TITLE_LG: int = 20
    FONT_SIZE_TITLE_MD: int = 16
    FONT_SIZE_BODY: int = 13
    FONT_SIZE_BODY_SM: int = 11
    FONT_SIZE_CAPTION: int = 10

    # ضخامت‌های فونت (Font Weight)
    WEIGHT_NORMAL: int = 400
    WEIGHT_MEDIUM: int = 500
    WEIGHT_SEMIBOLD: int = 600
    WEIGHT_BOLD: int = 700
