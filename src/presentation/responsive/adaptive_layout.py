# -*- coding: utf-8 -*-
"""ویجت کانتینر تطبیق‌پذیر برای چیدمان واکنش‌گرا در پنجره‌ها."""

from __future__ import annotations
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout
from src.presentation.responsive.breakpoint_manager import BreakpointManager, ScreenBreakpoint
from src.presentation.responsive.scale_manager import ScaleManager


class AdaptiveContainer(QWidget):
    """کانتینر هوشمند با قابلیت واکنش به تغییر اندازه صفحه."""

    breakpoint_changed = Signal(ScreenBreakpoint)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.scale_manager = ScaleManager()
        self._current_bp: ScreenBreakpoint | None = None

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        new_width = event.size().width()
        new_bp = BreakpointManager.get_breakpoint(new_width)

        if new_bp != self._current_bp:
            self._current_bp = new_bp
            self.breakpoint_changed.emit(new_bp)

    def get_current_breakpoint(self) -> ScreenBreakpoint:
        return BreakpointManager.get_breakpoint(self.width())

    def get_recommended_kpi_columns(self) -> int:
        return BreakpointManager.get_kpi_columns(self.width())
