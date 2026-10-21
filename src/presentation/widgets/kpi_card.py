"""کارت KPI — جایگزین واحد برای ۱۳ پیاده‌سازی تکراری.

پیش از این، در ۱۳ فایل داشبورد کارت‌های KPI جداگانه و تقریباً یکسانی وجود
داشت (``StatKPICard``، ``PerformanceMetricBox``، ``DocumentMetricBox``،
``FinancialMetricBox``، ``TopKpiCard``، ``TopKpiStatCard``، ``KpiMetricCard``،
``BiKpiCard`` و …) که منطق رنگ‌آمیزی در بعضی از آن‌ها با «sniff کردن متن»
انجام می‌شد (مثلاً ``"%" in value_str or "M" in value_str``) — که با تغییر
قالب عدد، رنگ به‌اشتباه عوض می‌شد.

این پیاده‌سازی واحد، رنگ را از **معنای عدد** می‌گیرد (نه از متن آن) و همهٔ
رنگ‌ها را از توکن‌های طراحی می‌گیرد (قانون R7).
"""

from __future__ import annotations

from enum import StrEnum

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from src.presentation.styles.theme import theme

__all__ = ["KpiCard", "KpiTrend"]


class KpiTrend(StrEnum):
    """جهت روند یک شاخص — تعیین‌کنندهٔ رنگ، مستقل از متن نمایشی."""

    NEUTRAL = "neutral"
    UP = "up"
    DOWN = "down"


class KpiCard(QFrame):
    """کارت نمایش یک شاخص کلیدی (مقدار، عنوان، روند)."""

    def __init__(
        self,
        title: str,
        value: str,
        trend_text: str = "",
        trend: KpiTrend = KpiTrend.NEUTRAL,
        icon: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("kpiCard")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setMinimumHeight(92)

        palette = theme.palette
        self.setStyleSheet(
            f"""
            QFrame#kpiCard {{
                background-color: {palette.surface};
                border: 1px solid {palette.border};
                border-radius: {theme.radius.xl}px;
            }}
            QLabel#kpiTitle {{
                color: {palette.text_secondary};
                font-size: {theme.typography.caption}px;
            }}
            QLabel#kpiValue {{
                color: {palette.text_primary};
                font-size: {theme.typography.headline}px;
                font-weight: 700;
            }}
            QLabel#kpiTrend {{
                font-size: {theme.typography.caption}px;
            }}
            QLabel#kpiIcon {{
                font-size: {theme.typography.title}px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(theme.spacing.md, theme.spacing.md, theme.spacing.md, theme.spacing.md)
        layout.setSpacing(theme.spacing.xs)

        header = QHBoxLayout()
        header.setSpacing(theme.spacing.sm)

        title_label = QLabel(title)
        title_label.setObjectName("kpiTitle")
        header.addWidget(title_label)
        header.addStretch(1)

        if icon:
            icon_label = QLabel(icon)
            icon_label.setObjectName("kpiIcon")
            header.addWidget(icon_label)

        value_label = QLabel(value)
        value_label.setObjectName("kpiValue")
        value_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        layout.addLayout(header)
        layout.addWidget(value_label)

        if trend_text:
            trend_label = QLabel(trend_text)
            trend_label.setObjectName("kpiTrend")
            trend_label.setStyleSheet(f"color: {self._trend_color(trend)};")
            layout.addWidget(trend_label)

    @staticmethod
    def _trend_color(trend: KpiTrend) -> str:
        """رنگ روند بر اساس معنای عدد."""
        palette = theme.palette
        if trend is KpiTrend.UP:
            return palette.green_600
        if trend is KpiTrend.DOWN:
            return palette.red_600
        return palette.text_secondary
