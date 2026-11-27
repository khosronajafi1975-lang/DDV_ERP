"""سربرگ فهرست رانندگان — کلاس DriverHeader.

نام فایل: driver_header.py
مسیر ویندوز:
D:\\DDV_ERP\\src\\modules\\dg07_driver_management\\presentation\\views\\driver_header.py
تصویر:
D:\\DDV_ERP\\src\\resources\\images\\driver_header.webp
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel, QSizePolicy, QVBoxLayout, QWidget


def _banner_file() -> Path | None:
    here = Path(__file__).resolve()
    names = ("driver_header.webp", "driver_header.png", "driver_header.jpg")
    roots = [
        here.parent,
        here.parents[2] / "resources" / "images",
        here.parents[3] / "resources" / "images",
        here.parents[4] / "resources" / "images",
        here.parents[4] / "src" / "resources" / "images",
        Path.cwd() / "src" / "resources" / "images",
        Path.cwd() / "resources" / "images",
    ]
    for root in roots:
        for name in names:
            path = root / name
            if path.is_file():
                return path
    return None


class DriverHeader(QWidget):
    """بنر آماده (نقشه، راننده، عنوان، آیکن) تمام‌عرض. متن جدا ساخته نمی‌شود."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("driverListHeader")
        self.setFixedHeight(190)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            "QWidget#driverListHeader { background-color: #021C43; border-radius: 12px; }"
            "QLabel { background: transparent; border: none; }"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self._label = QLabel()
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setScaledContents(False)
        self._label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self._label)
        found = _banner_file()
        self._source = QPixmap(str(found)) if found is not None else QPixmap()
        self._paint()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._paint()

    def _paint(self) -> None:
        if self._source.isNull():
            return
        self._label.setPixmap(
            self._source.scaled(
                max(self.width(), 1),
                max(self.height(), 1),
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
