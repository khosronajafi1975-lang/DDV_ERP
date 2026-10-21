"""آیکون‌های سفارشی — جایگزین واحد برای ۴ کپی ``ModernChevronLeft/Right``.

پیش از این، ``ModernChevronLeft`` سه بار (dg07، dg08، dg09 — دو نسخه بایت‌به‌بایت
یکسان) و ``ModernChevronRight`` یک بار (dg10) کپی شده بود، با رنگ‌ها و اندازه‌های
متفاوت برای یک آیکون واحد.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from src.presentation.styles.theme import theme

__all__ = ["ChevronIcon"]


class ChevronIcon(QWidget):
    """آیکون فلش (چپ/راست) با رنگ و اندازهٔ استاندارد."""

    def __init__(
        self,
        direction: str = "left",
        color: str | None = None,
        size: int = 16,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._direction = direction
        self._color = color or theme.palette.sky_600
        self.setFixedSize(size, size)

    def paintEvent(self, event) -> None:  # noqa: ARG002, N802 - نام پیش‌فرض Qt
        """رسم فلش."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(self._color))
        pen.setWidthF(1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)

        width = self.width()
        height = self.height()
        mid_y = height / 2
        tip_x = width * 0.28 if self._direction == "left" else width * 0.72
        back_x = width * 0.68 if self._direction == "left" else width * 0.32

        painter.drawLine(
            QPointF(tip_x, mid_y - height * 0.28),
            QPointF(back_x, mid_y),
        )
        painter.drawLine(
            QPointF(tip_x, mid_y + height * 0.28),
            QPointF(back_x, mid_y),
        )
