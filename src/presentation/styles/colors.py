# -*- coding: utf-8 -*-
"""پالت رنگ‌های سازمانی و استاندارد سیستم جامع DDV_ERP."""

from __future__ import annotations


class BrandColors:
    # پالت سرمه‌ای و سازمانی (Brand & Sidebar)
    NAVY_PRIMARY: str = "#1B3458"       # RGB(27, 52, 88) - سایدبار
    NAVY_TOPBAR: str = "#1F427A"        # RGB(31, 66, 122) - هدر و نوار بالا
    NAVY_HOVER: str = "#2B5288"
    NAVY_ACTIVE: str = "#142742"

    # رنگ‌های تاکیدی و اکشن (Accent Colors)
    BLUE_ACCENT: str = "#1976D2"
    BLUE_LIGHT: str = "#EBF3FC"

    # وضعیت‌ها و شاخص‌ها (Status Colors)
    SUCCESS: str = "#10B981"
    WARNING: str = "#F59E0B"
    DANGER: str = "#EF4444"
    INFO: str = "#0EA5E9"

    # پس‌زمینه‌ها و سطوح (Backgrounds & Surfaces)
    BG_WINDOW: str = "#F1F5F9"
    BG_CARD: str = "#FFFFFF"
    BORDER_LIGHT: str = "#E2E8F0"
    BORDER_INPUT: str = "#CBD5E1"

    # متون (Text Colors)
    TEXT_PRIMARY: str = "#0F172A"
    TEXT_MUTED: str = "#64748B"
    TEXT_WHITE: str = "#FFFFFF"

    # حالت‌های غیرفعال (Disabled States)
    DISABLED_BG: str = "#E2E8F0"
    DISABLED_TEXT: str = "#94A3B8"
