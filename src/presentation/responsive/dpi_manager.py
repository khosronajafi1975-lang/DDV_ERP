# -*- coding: utf-8 -*-
"""مدیریت مقیاس DPI سیستم و فعال‌سازی High-DPI در پلتفرم."""

from __future__ import annotations
import os
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication


class DPIManager:
    """کلاس مدیریت DPI و یکپارچه‌سازی رزولوشن مانیتور."""

    @staticmethod
    def setup_high_dpi_support() -> None:
        """باید قبل از ساخت نمونه QApplication فراخوانی شود."""
        os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
        os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

    @staticmethod
    def get_screen_scale() -> float:
        """دریافت ضریب مقیاس واقعی صفحه نمایش."""
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return 1.0
        # نسبت DPI منطقی به ۹۶ پیکسل استاندارد ویندوز
        dpi = screen.logicalDotsPerInch()
        scale = dpi / 96.0
        return max(1.0, round(scale, 2))
