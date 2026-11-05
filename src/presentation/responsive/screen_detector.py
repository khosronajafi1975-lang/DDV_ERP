# -*- coding: utf-8 -*-
"""شناسایی مشخصات نمایشگر فیزیکی و مانیتور فعال."""

from __future__ import annotations
from dataclasses import dataclass
from PySide6.QtGui import QGuiApplication, QScreen
from PySide6.QtWidgets import QWidget


@dataclass(frozen=True)
class ScreenInfo:
    name: str
    width: int
    height: int
    logical_dpi: float
    device_pixel_ratio: float
    is_primary: bool


class ScreenDetector:
    """کلاس مسئول مانیتورینگ مشخصات فیزیکی صفحه نمایش."""

    @staticmethod
    def get_current_screen(widget: QWidget | None = None) -> QScreen | None:
        """یافتن اسکرینی که ویجت یا پنجره در آن قرار دارد."""
        if widget and widget.windowHandle():
            screen = widget.windowHandle().screen()
            if screen:
                return screen
        return QGuiApplication.primaryScreen()

    @classmethod
    def get_screen_info(cls, widget: QWidget | None = None) -> ScreenInfo:
        screen = cls.get_current_screen(widget)
        if not screen:
            return ScreenInfo(
                name="Unknown",
                width=1920,
                height=1080,
                logical_dpi=96.0,
                device_pixel_ratio=1.0,
                is_primary=True,
            )

        geo = screen.geometry()
        return ScreenInfo(
            name=screen.name(),
            width=geo.width(),
            height=geo.height(),
            logical_dpi=float(screen.logicalDotsPerInch()),
            device_pixel_ratio=float(screen.devicePixelRatio()),
            is_primary=(screen == QGuiApplication.primaryScreen()),
        )
