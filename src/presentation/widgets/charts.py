"""کتابخانهٔ نمودار — جایگزین واحد برای ۵ دونات و ۴ نمودار خطی تکراری.

نقص‌هایی که در نسخه‌های تکراری وجود داشت و اینجا رفع شده‌اند:

* **بدون guard اندازه:** ``dg21.CommandDonutChart`` در حالت فشرده، ``QRectF`` با
  اندازهٔ منفی می‌ساخت (هشدار «invalid geometry» در Qt).
* **گریدلین دو رنگ:** ``dg21.CommandTrendLineChart`` رنگ قلم را در انتهای هر
  تکرار حلقه reset می‌کرد، بنابراین یک در میان گریدلین‌ها رنگ متفاوتی
  داشت.
* **کلیپ مقیاس:** مقدارهای بزرگ‌تر از سقف ثابت در ``dg21`` بالای ناحیهٔ
  رسم می‌رفتند.
* **مقیاس ثابت ۰..۱۰۰:** ``dg15.HorizontalBarWidget`` برای مقدار > 100
  ضریب کشش منفی می‌ساخت.
* **نرمال‌سازی نشدن:** سهم‌های دونات بدون نرمال‌سازی رسم می‌شدند و در
  مجموع ناقص، شکاف در دایره ایجاد می‌کرد.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from src.presentation.styles.theme import theme

__all__ = ["DonutChart", "LineChart", "HorizontalBarChart", "ChartSeries"]


@dataclass(frozen=True)
class ChartSeries:
    """یک سری دادهٔ نمودار خطی."""

    name: str
    values: tuple[float, ...]
    color: str


class DonutChart(QWidget):
    """نمودار دونات با نرمال‌سازی، guard اندازه و رنگ‌های توکن‌محور."""

    def __init__(
        self,
        items: Sequence[tuple[str, float, str]] = (),
        center_value: str = "",
        center_caption: str = "",
        hole_factor: float = 0.62,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._items = list(items)
        self._center_value = center_value
        self._center_caption = center_caption
        self._hole_factor = hole_factor

    def set_items(self, items: Sequence[tuple[str, float, str]]) -> None:
        """به‌روزرسانی داده‌های نمودار."""
        self._items = list(items)
        self.update()

    def set_center_text(self, value: str, caption: str = "") -> None:
        """به‌روزرسانی متن مرکزی نمودار."""
        self._center_value = value
        self._center_caption = caption
        self.update()

    def paintEvent(self, event) -> None:  # noqa: ARG002, N802 - نام پیش‌فرض Qt
        """رسم نمودار دونات."""
        if not self._items:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(2, 2, -2, -2)
        size = min(rect.width(), rect.height())
        if size <= 0:
            return

        side = int(size)
        left = rect.x() + (rect.width() - side) // 2
        top = rect.y() + (rect.height() - side) // 2
        square = QRectF(left, top, side, side)

        total = sum(max(float(value), 0.0) for _, value, _ in self._items)
        if total <= 0:
            return

        start_angle = 90 * 16
        for _, value, color in self._items:
            numeric = max(float(value), 0.0)
            if numeric <= 0:
                continue
            span = int(-(numeric / total) * 360 * 16)
            painter.setBrush(QColor(color))
            painter.setPen(QPen(QColor(theme.palette.surface), 1))
            painter.drawPie(square, start_angle, span)
            start_angle += span

        hole_side = side * self._hole_factor
        painter.setBrush(QColor(theme.palette.surface))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(
            QRectF(
                left + (side - hole_side) / 2,
                top + (side - hole_side) / 2,
                hole_side,
                hole_side,
            )
        )

        if self._center_value:
            painter.setPen(QColor(theme.palette.text_primary))
            value_font = QFont(painter.font())
            value_font.setPixelSize(theme.typography.title)
            value_font.setBold(True)
            painter.setFont(value_font)
            painter.drawText(
                QRectF(left, top + side * 0.30, side, side * 0.30),
                Qt.AlignmentFlag.AlignCenter,
                self._center_value,
            )

        if self._center_caption:
            painter.setPen(QColor(theme.palette.text_secondary))
            caption_font = QFont(painter.font())
            caption_font.setPixelSize(theme.typography.caption)
            painter.setFont(caption_font)
            painter.drawText(
                QRectF(left, top + side * 0.58, side, side * 0.22),
                Qt.AlignmentFlag.AlignCenter,
                self._center_caption,
            )


class LineChart(QWidget):
    """نمودار خطی با گریدلین هم‌رنگ، مقیاس خودکار و بدون کلیپ."""

    def __init__(
        self,
        labels: Sequence[str] = (),
        series: Sequence[ChartSeries] = (),
        value_suffix: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._labels = list(labels)
        self._series = list(series)
        self._value_suffix = value_suffix

    def set_data(
        self,
        labels: Sequence[str],
        series: Sequence[ChartSeries],
        value_suffix: str = "",
    ) -> None:
        """به‌روزرسانی داده‌های نمودار."""
        self._labels = list(labels)
        self._series = list(series)
        self._value_suffix = value_suffix
        self.update()

    def paintEvent(self, event) -> None:  # noqa: ARG002, N802 - نام پیش‌فرض Qt
        """رسم نمودار خطی."""
        if not self._series or not self._labels:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        palette = theme.palette
        rect = self.rect().adjusted(1, 1, -1, -1)
        if rect.width() <= 20 or rect.height() <= 20:
            return

        left_pad = 44
        right_pad = 12
        top_pad = 12
        bottom_pad = 26

        plot_left = rect.left() + left_pad
        plot_right = rect.right() - right_pad
        plot_top = rect.top() + top_pad
        plot_bottom = rect.bottom() - bottom_pad

        plot_width = plot_right - plot_left
        plot_height = plot_bottom - plot_top
        if plot_width <= 0 or plot_height <= 0:
            return

        max_value = 0.0
        for item in self._series:
            for value in item.values:
                max_value = max(max_value, float(value))
        if max_value <= 0:
            max_value = 1.0
        # سرآمد ۱۵٪ تا بالاترین نقطه به لبه نچسبد.
        y_max = max_value * 1.15

        grid_pen = QPen(QColor(palette.slate_200))
        grid_pen.setWidth(1)
        painter.setPen(grid_pen)
        for step in range(5):
            y = plot_bottom - plot_height * step / 4
            painter.drawLine(int(plot_left), int(y), int(plot_right), int(y))

        painter.setPen(QColor(palette.text_secondary))
        label_font = QFont(painter.font())
        label_font.setPixelSize(theme.typography.caption)
        painter.setFont(label_font)
        for step in range(5):
            y = plot_bottom - plot_height * step / 4
            value = y_max * step / 4
            painter.drawText(
                QRectF(rect.left(), y - 9, left_pad - 6, 18),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                f"{value:.0f}{self._value_suffix}",
            )

        count = len(self._labels)
        step_x = plot_width / max(count - 1, 1)

        painter.setPen(QColor(palette.text_secondary))
        for index, label in enumerate(self._labels):
            x = plot_left + step_x * index
            painter.drawText(
                QRectF(x - step_x / 2, plot_bottom + 4, step_x, 18),
                Qt.AlignmentFlag.AlignCenter,
                label,
            )

        for item in self._series:
            if not item.values:
                continue
            pen = QPen(QColor(item.color))
            pen.setWidthF(2.0)
            painter.setPen(pen)
            previous: tuple[float, float] | None = None
            for index, raw in enumerate(item.values):
                value = float(raw)
                # کلیپ مقدار به بازهٔ نمودار (رفع سرریز از سقف مقیاس).
                clamped = min(max(value, 0.0), y_max)
                x = plot_left + step_x * index
                y = plot_bottom - (clamped / y_max) * plot_height
                if previous is not None:
                    painter.drawLine(int(previous[0]), int(previous[1]), int(x), int(y))
                previous = (x, y)
            painter.setBrush(QColor(item.color))
            for index, raw in enumerate(item.values):
                value = float(raw)
                clamped = min(max(value, 0.0), y_max)
                x = plot_left + step_x * index
                y = plot_bottom - (clamped / y_max) * plot_height
                painter.drawEllipse(QRectF(x - 3, y - 3, 6, 6))


class HorizontalBarChart(QWidget):
    """نمودار میله‌ای افقی با مقیاس خودکار (بدون ضریب کشش منفی)."""

    def __init__(
        self,
        items: Sequence[tuple[str, float, str]] = (),
        value_suffix: str = "%",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._items = list(items)
        self._value_suffix = value_suffix

    def set_items(self, items: Sequence[tuple[str, float, str]]) -> None:
        """به‌روزرسانی داده‌های نمودار."""
        self._items = list(items)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: ARG002, N802 - نام پیش‌فرض Qt
        """رسم میله‌ها."""
        if not self._items:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        palette = theme.palette
        rect = self.rect().adjusted(1, 1, -1, -1)
        if rect.width() <= 40 or rect.height() <= 10:
            return

        label_width = 90
        value_width = 44
        bar_left = rect.left() + label_width
        bar_right = rect.right() - value_width
        bar_width = bar_right - bar_left
        if bar_width <= 0:
            return

        max_value = max((float(value) for _, value, _ in self._items), default=0.0)
        if max_value <= 0:
            max_value = 1.0

        row_height = rect.height() / len(self._items)
        bar_height = max(int(row_height * 0.45), 4)

        label_font = QFont(painter.font())
        label_font.setPixelSize(theme.typography.caption)

        for index, (label, value, color) in enumerate(self._items):
            center_y = rect.top() + row_height * index + row_height / 2
            bar_top = center_y - bar_height / 2

            painter.setFont(label_font)
            painter.setPen(QColor(palette.text_secondary))
            painter.drawText(
                QRectF(rect.right() - label_width, center_y - 10, label_width - 6, 20),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                label,
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(palette.slate_100))
            painter.drawRoundedRect(QRectF(bar_left, bar_top, bar_width, bar_height), 4, 4)

            filled = bar_width * (min(max(float(value), 0.0), max_value) / max_value)
            painter.setBrush(QColor(color))
            painter.drawRoundedRect(QRectF(bar_left, bar_top, filled, bar_height), 4, 4)

            painter.setFont(label_font)
            painter.setPen(QColor(palette.text_primary))
            painter.drawText(
                QRectF(rect.left(), center_y - 10, value_width - 4, 20),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                f"{float(value):.0f}{self._value_suffix}",
            )
