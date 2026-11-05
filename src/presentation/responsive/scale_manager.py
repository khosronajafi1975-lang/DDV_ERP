# -*- coding: utf-8 -*-
"""مدیریت ضریب مقیاس (Scale Factor) تطبیقی و تنظیمات دستی کاربر."""

from __future__ import annotations
from enum import Enum
from PySide6.QtCore import QObject, Signal
from src.presentation.responsive.dpi_manager import DPIManager


class UIUserDensity(Enum):
    AUTO = "خودکار"
    COMPACT = "فشرده"
    STANDARD = "استاندارد"
    LARGE = "بزرگ"


class ScaleManager(QObject):
    """مدیریت متمرکز محاسبه ضریب مقیاس برنامه."""

    scale_changed = Signal(float)

    def __init__(self) -> None:
        super().__init__()
        self._density_mode: UIUserDensity = UIUserDensity.AUTO
        self._custom_scale: float = 1.0

    @property
    def density_mode(self) -> UIUserDensity:
        return self._density_mode

    def set_density_mode(self, mode: UIUserDensity) -> None:
        if self._density_mode != mode:
            self._density_mode = mode
            self.scale_changed.emit(self.get_active_scale())

    def get_active_scale(self) -> float:
        """محاسبه مقیاس نهایی بر اساس حالت انتخابی."""
        if self._density_mode == UIUserDensity.COMPACT:
            return 0.85
        elif self._density_mode == UIUserDensity.STANDARD:
            return 1.00
        elif self._density_mode == UIUserDensity.LARGE:
            return 1.20
        else:
            # حالت خودکار: محاسبه از روی DPI واقعی سیستم
            return DPIManager.get_screen_scale()

    def scale_px(self, base_px: int) -> int:
        """تبدیل پیکسل استاندارد به پیکسل مقیاس‌شده."""
        return int(round(base_px * self.get_active_scale()))
