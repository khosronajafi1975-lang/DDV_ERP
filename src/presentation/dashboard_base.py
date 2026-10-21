"""پایهٔ مشترک داشبوردهای DG.

هر ۲۱ ماژول DG یک داشبورد دارد و پیش از این هر کدام ساختار، سبک و کارت‌های
متفاوتی داشتند (۴ شکل متفاوت، ۱۳ کارت KPI تکراری، ۵ دونات و ۴ نمودار خطی
مستقل). این کلاس پایه، اسکلت استاندارد همهٔ داشبوردها را تعریف می‌کند:

* سربرگ با عنوان ماژول و زیرعنوان
* ردیف شاخص‌های کلیدی (KPI) که از داده‌های واقعی پر می‌شود
* ناحیهٔ محتوا
* حالت خالی استاندارد وقتی داده‌ای وجود ندارد

قانون R5 رعایت می‌شود: اگر داده‌ای نباشد، ``EmptyState`` نمایش داده می‌شود و
**هیچ عدد ساختگی** نشان داده نمی‌شود.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.core.contracts.dashboard_metrics import DashboardSnapshot
from src.presentation.styles.theme import theme
from src.presentation.widgets.charts import ChartSeries, DonutChart, LineChart
from src.presentation.widgets.empty_state import EmptyState
from src.presentation.widgets.kpi_card import KpiCard, KpiTrend

logger = logging.getLogger("DDV_ERP.Presentation.DashboardBase")

__all__ = ["BaseDashboardView"]


class BaseDashboardView(QWidget):
    """پایهٔ مشترک داشبوردهای ماژول‌های DG."""

    #: کد ماژول (مثلاً ``DG05``) — برای دریافت snapshot متناظر.
    module_code: str = ""

    def __init__(self, metrics_provider=None, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("dashboardView")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet(f"background-color: {theme.palette.app_background};")

        self._metrics_provider = metrics_provider
        self._snapshot: DashboardSnapshot | None = None

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setStyleSheet("border: none; background: transparent;")

        self._content = QWidget()
        self._content.setStyleSheet("background: transparent;")
        self._content_layout = QVBoxLayout(self._content)
        self._content_layout.setContentsMargins(theme.spacing.xl, theme.spacing.xl, theme.spacing.xl, theme.spacing.xl)
        self._content_layout.setSpacing(theme.spacing.lg)

        self._scroll.setWidget(self._content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self._scroll)

    # ------------------------------------------------------------------
    # اجزای قابل‌بازنویسی توسط ماژول‌ها
    # ------------------------------------------------------------------
    def build_header(self, title: str, subtitle: str = "") -> QWidget:
        """سربرگ استاندارد داشبورد."""
        header = QFrame()
        header.setObjectName("dashboardHeader")
        header.setStyleSheet(
            f"""
            QFrame#dashboardHeader {{
                background-color: {theme.palette.surface};
                border: 1px solid {theme.palette.border};
                border-radius: {theme.radius.xl}px;
            }}
            QLabel#dashboardTitle {{
                color: {theme.palette.text_primary};
                font-size: {theme.typography.title}px;
                font-weight: 700;
            }}
            QLabel#dashboardSubtitle {{
                color: {theme.palette.text_secondary};
                font-size: {theme.typography.caption}px;
            }}
            """
        )
        layout = QHBoxLayout(header)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.md)

        title_label = QLabel(title)
        title_label.setObjectName("dashboardTitle")
        layout.addWidget(title_label)
        layout.addStretch(1)

        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("dashboardSubtitle")
            layout.addWidget(subtitle_label)

        return header

    def build_kpi_row(self, metrics: Sequence) -> QWidget:
        """ردیف کارت‌های KPI از روی شاخص‌های واقعی.

        Returns
        -------
        QWidget
            یک کانتینر با چیدمان افقی که کارت‌ها را در خود دارد.
        """
        row = QHBoxLayout()
        row.setSpacing(theme.spacing.md)
        for metric in metrics:
            trend = KpiTrend.NEUTRAL
            try:
                trend = KpiTrend(metric.trend.value)
            except (AttributeError, ValueError):
                trend = KpiTrend.NEUTRAL
            card = KpiCard(
                title=metric.label,
                value=metric.value,
                trend_text=metric.trend_text,
                trend=trend,
            )
            row.addWidget(card, 1)

        container = QWidget()
        container.setLayout(row)
        return container

    def build_empty_state(self, reason: str) -> QWidget:
        """حالت خالی استاندارد."""
        return EmptyState(
            title="داده‌ای برای نمایش وجود ندارد",
            description=reason or "این ماژول در مرحلهٔ جاری دادهٔ عملیاتی ثبت‌شده ندارد.",
        )

    # ------------------------------------------------------------------
    # چرخهٔ داده
    # ------------------------------------------------------------------
    def load_snapshot(self):
        """دریافت snapshot داده از ارائه‌دهندهٔ metrics (در صورت وجود)."""
        if self._metrics_provider is None:
            self._snapshot = None
            return None
        try:
            self._snapshot = self._metrics_provider.snapshot(self.module_code)
        except Exception as exc:  # noqa: BLE001 - خطای داده نباید UI را بشکند
            logger.error("دریافت snapshot برای %s ناموفق بود: %s", self.module_code, exc)
            self._snapshot = None
        return self._snapshot

    @property
    def snapshot(self) -> DashboardSnapshot | None:
        """آخرین snapshot دریافت‌شده."""
        return self._snapshot

    # ------------------------------------------------------------------
    # کمکی‌های ساخت نمودار
    # ------------------------------------------------------------------
    @staticmethod
    def make_donut(items, center_value: str = "", center_caption: str = "") -> DonutChart:
        """ساخت دونات از کتابخانهٔ مشترک."""
        return DonutChart(items=items, center_value=center_value, center_caption=center_caption)

    @staticmethod
    def make_line(labels, series: Sequence[ChartSeries], value_suffix: str = "") -> LineChart:
        """ساخت نمودار خطی از کتابخانهٔ مشترک."""
        return LineChart(labels=labels, series=series, value_suffix=value_suffix)
