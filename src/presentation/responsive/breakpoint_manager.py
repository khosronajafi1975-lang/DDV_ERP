# -*- coding: utf-8 -*-
"""مدیریت نقاط شکست (Breakpoints) برای چیدمان‌های واکنش‌گرا."""

from __future__ import annotations
from enum import Enum


class ScreenBreakpoint(Enum):
    COMPACT = "فشرده / لپ‌تاپ کوچک"   # عرض کمتر از 1200 پیکسل
    STANDARD = "استاندارد / اداری"     # عرض بین 1200 تا 1600 پیکسل
    WIDE = "عریض / فول اچ‌دی"           # عرض بین 1600 تا 2000 پیکسل
    ULTRA_WIDE = "فوق عریض / 4K"        # عرض بیشتر از 2000 پیکسل


class BreakpointManager:
    """کلاس تحلیل ابعاد پنجره و تعیین دسته‌بندی اندازه صفحه."""

    # آستانه‌های تفکیک پیکسل
    BREAKPOINT_COMPACT_MAX: int = 1200
    BREAKPOINT_STANDARD_MAX: int = 1600
    BREAKPOINT_WIDE_MAX: int = 2000

    @classmethod
    def get_breakpoint(cls, window_width: int) -> ScreenBreakpoint:
        """تشخیص وضعیت بر اساس عرض جاری پنجره."""
        if window_width < cls.BREAKPOINT_COMPACT_MAX:
            return ScreenBreakpoint.COMPACT
        elif window_width < cls.BREAKPOINT_STANDARD_MAX:
            return ScreenBreakpoint.STANDARD
        elif window_width < cls.BREAKPOINT_WIDE_MAX:
            return ScreenBreakpoint.WIDE
        else:
            return ScreenBreakpoint.ULTRA_WIDE

    @classmethod
    def get_kpi_columns(cls, window_width: int) -> int:
        """تعیین تعداد ستون‌های کارت‌های آماری بر اساس عرض پنجره."""
        bp = cls.get_breakpoint(window_width)
        if bp == ScreenBreakpoint.COMPACT:
            return 2
        elif bp == ScreenBreakpoint.STANDARD:
            return 4
        elif bp == ScreenBreakpoint.WIDE:
            return 4
        else:
            return 6
