"""DG15 — داشبورد مدیریت رهگیری محموله.

پس از فاز ۴ (P4-01..P4-07) این ویو:

* دونات و نمودار میله‌ای محلی (``DonutChartWidget`` و ``HorizontalBarWidget``)
  حذف شده‌اند و به‌جای آن‌ها از :class:`src.presentation.widgets.DonutChart` و
  :class:`src.presentation.widgets.HorizontalBarChart` استفاده می‌شود؛ در نتیجه
  رنگ سوراخِ مرکزی از توکن‌ها می‌آید و متن مرکزی هم‌تراز است (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ «۱۲٫۶ روز» و سایر اعداد ثابت حذف شده‌اند و
  همهٔ شاخص‌ها فقط از ``DashboardQueryService`` می‌آیند؛ در نبود داده حالت خالی
  (:class:`EmptyState`) نشان داده می‌شود (قانون R5).
"""

from __future__ import annotations

import logging
import re
from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.contracts.dashboard_metrics import (
    NO_DATA_AVAILABLE,
    DashboardMetricsProvider,
    DashboardSnapshot,
    MetricPoint,
)
from src.presentation.dashboard_base import BaseDashboardView
from src.presentation.styles.theme import theme
from src.presentation.widgets import (
    DonutChart,
    HorizontalBarChart,
    SectionCard,
)

logger = logging.getLogger("DDV_ERP.Presentation.DG15")

__all__ = ["DG15DashboardView"]

_TITLE = "مدیریت رهگیری محموله — DG15"
_SUBTITLE = "رهگیری محموله‌ها، وسایل نقلیه و کانتینرها در سراسر مسیر حمل و نقل"

#: ابزارهای رهگیری — شرح ثابتِ قابلیت‌ها (بدون دادهٔ ساختگی).
_TRACKING_ACTIONS: tuple[tuple[str, str, str], ...] = (
    ("تنظیمات رهگیری", "تنظیمات و اعلان‌ها", "⚙️"),
    ("گزارش عملکرد", "گزارش‌های رهگیری", "📈"),
    ("هشدارها و تاخیرها", "مشاهدهٔ هشدارها", "🔔"),
    ("نمایش مسیرها", "پایش مسیرهای ترانزیتی", "🗺️"),
    ("رهگیری کانتینر", "جست‌وجوی کانتینر", "📦"),
    ("رهگیری وسیلهٔ نقلیه", "جست‌وجوی وسیلهٔ نقلیه", "🚚"),
    ("رهگیری محموله", "جست‌وجوی سریع محموله", "🔍"),
)

_ACCENTS: tuple[str, ...] = (
    theme.palette.sky_600,
    theme.palette.blue_600,
    theme.palette.green_600,
    theme.palette.amber_500,
    theme.palette.red_600,
    theme.palette.slate_600,
)

_NUMBER_PATTERN = re.compile(r"-?\d+(?:\.\d+)?")
_DIGIT_TRANSLATION = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

_PANEL_QSS = f"""
QFrame#dg15Panel {{
    background-color: {theme.palette.surface};
    border: 1px solid {theme.palette.border};
    border-radius: {theme.radius.lg}px;
}}
QLabel#panelHeading {{
    color: {theme.palette.text_primary};
    font-size: {theme.typography.body_large}px;
    font-weight: 700;
}}
QLabel#panelCaption {{
    color: {theme.palette.text_secondary};
    font-size: {theme.typography.caption}px;
}}
"""

_ROW_QSS = f"""
QFrame#metricRow {{
    background-color: {theme.palette.slate_50};
    border: 1px solid {theme.palette.slate_200};
    border-radius: {theme.radius.sm}px;
}}
QLabel#metricRowTitle {{
    color: {theme.palette.text_secondary};
    font-size: {theme.typography.caption}px;
}}
QLabel#metricRowValue {{
    color: {theme.palette.text_primary};
    font-size: {theme.typography.body}px;
    font-weight: 700;
}}
"""

_TABLE_QSS = f"""
QTableWidget {{
    background-color: transparent;
    border: none;
    gridline-color: {theme.palette.slate_200};
    font-size: {theme.typography.body}px;
    color: {theme.palette.text_primary};
}}
QHeaderView::section {{
    background-color: {theme.palette.slate_50};
    color: {theme.palette.text_secondary};
    border: none;
    border-bottom: 1px solid {theme.palette.border};
    padding: {theme.spacing.xs}px;
    font-weight: 700;
}}
QTableWidget::item {{
    padding: {theme.spacing.xs}px;
}}
"""

_BUTTON_QSS = f"""
QPushButton {{
    background-color: {theme.palette.sky_600};
    color: {theme.palette.text_inverse};
    border: none;
    border-radius: {theme.radius.md}px;
    padding: {theme.spacing.sm}px {theme.spacing.lg}px;
    font-size: {theme.typography.body}px;
    font-weight: 700;
}}
QPushButton:hover {{
    background-color: {theme.palette.sky_700};
}}
"""


def _default_metrics_provider() -> DashboardMetricsProvider:
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت تنبل می‌سازد."""
    from src.infrastructure.analytics.dashboard_query_service import DashboardQueryService
    from src.infrastructure.database.engine import get_engine

    return DashboardQueryService(get_engine)


def _numeric_value(text: str) -> float | None:
    """عدد یک شاخص را از متن قالب‌بندی‌شدهٔ آن استخراج می‌کند."""
    normalized = text.translate(_DIGIT_TRANSLATION).replace(",", "").replace("٬", "")
    match = _NUMBER_PATTERN.search(normalized)
    return float(match.group()) if match else None


def _chart_points(metrics: Sequence[MetricPoint]) -> list[tuple[str, float]]:
    """شاخص‌های عددی snapshot را به نقاط نمودار تبدیل می‌کند."""
    points: list[tuple[str, float]] = []
    for metric in metrics:
        value = _numeric_value(metric.value)
        if value is not None:
            points.append((metric.label, value))
    return points


class DG15DashboardView(BaseDashboardView):
    """داشبورد مدیریت رهگیری محموله (DG15)."""

    module_code = "DG15"

    def __init__(
        self,
        metrics_provider: DashboardMetricsProvider | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(metrics_provider, parent)
        if self._metrics_provider is None:
            try:
                self._metrics_provider = _default_metrics_provider()
            except Exception as exc:  # noqa: BLE001 - نبود DB نباید UI را بشکند
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG15 ناموفق بود: %s", exc)

        self._kpi_layout: QVBoxLayout
        self._events_layout: QVBoxLayout
        self._shipments_layout: QVBoxLayout
        self._positions_layout: QVBoxLayout
        self._fleet_layout: QVBoxLayout
        self._delays_layout: QVBoxLayout
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، شاخص‌ها، رویدادها، پایش و تحلیل‌ها."""
        self._content_layout.addWidget(self._build_header_row())

        kpi_area = QWidget()
        self._kpi_layout = QVBoxLayout(kpi_area)
        self._kpi_layout.setContentsMargins(0, 0, 0, 0)
        self._kpi_layout.setSpacing(theme.spacing.sm)
        self._content_layout.addWidget(kpi_area)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(theme.spacing.lg)

        events_frame, self._events_layout = self._build_panel("آخرین رویدادهای رهگیری")
        mid_row.addWidget(events_frame, 3)

        shipments_frame, self._shipments_layout = self._build_panel("محموله‌های در حال مسیر")
        mid_row.addWidget(shipments_frame, 5)

        positions_frame, self._positions_layout = self._build_panel("پایش زندهٔ موقعیت‌ها")
        mid_row.addWidget(positions_frame, 4)
        self._content_layout.addLayout(mid_row)

        analytics_row = QHBoxLayout()
        analytics_row.setSpacing(theme.spacing.lg)

        fleet_frame, self._fleet_layout = self._build_panel("وضعیت ناوگان")
        analytics_row.addWidget(fleet_frame, 3)

        delays_frame, self._delays_layout = self._build_panel("تاخیرات به تفکیک علت")
        analytics_row.addWidget(delays_frame, 3)
        self._content_layout.addLayout(analytics_row)

        self._content_layout.addWidget(self._build_actions_panel())
        self._content_layout.addStretch(1)

    def _build_header_row(self) -> QWidget:
        """سربرگ استاندارد به‌همراه دکمهٔ نوسازی داده."""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(theme.spacing.md)
        layout.addWidget(self.build_header(_TITLE, _SUBTITLE), 1)

        refresh_button = QPushButton("نوسازی داده‌ها")
        refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_button.setStyleSheet(_BUTTON_QSS)
        refresh_button.clicked.connect(self.refresh)
        layout.addWidget(refresh_button, 0, Qt.AlignmentFlag.AlignVCenter)
        return container

    def _build_panel(self, title: str) -> tuple[QWidget, QVBoxLayout]:
        """کارت بخش با بدنهٔ قابل‌پرکردن."""
        frame = QFrame()
        frame.setObjectName("dg15Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)
        return frame, layout

    def _build_actions_panel(self) -> QWidget:
        """نوار ابزارهای رهگیری (بدون دکمه‌های بی‌اثر)."""
        frame = QFrame()
        frame.setObjectName("dg15Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("ابزارهای رهگیری")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        grid = QGridLayout()
        grid.setSpacing(theme.spacing.sm)
        for index, (title, description, icon) in enumerate(_TRACKING_ACTIONS):
            card = SectionCard(
                title=title,
                description=description,
                icon=icon,
                accent=_ACCENTS[index % len(_ACCENTS)],
            )
            grid.addWidget(card, index // 4, index % 4)
        layout.addLayout(grid)
        return frame

    # ------------------------------------------------------------------
    # چرخهٔ داده
    # ------------------------------------------------------------------
    def refresh(self) -> None:
        """دریافت دوبارهٔ snapshot و بازسازی بخش‌های داده‌محور."""
        snapshot = self.load_snapshot()
        self._apply_snapshot(snapshot)

    def _apply_snapshot(self, snapshot: DashboardSnapshot | None) -> None:
        """نمایش شاخص‌های واقعی یا حالت خالی."""
        metrics: Sequence[MetricPoint] = ()
        reason = NO_DATA_AVAILABLE
        if snapshot is not None:
            reason = snapshot.unavailable_reason or NO_DATA_AVAILABLE
            if snapshot.has_data:
                metrics = snapshot.metrics

        self._clear_layout(self._kpi_layout)
        if metrics:
            row = self.build_kpi_row(metrics)
            if isinstance(row, QWidget):
                self._kpi_layout.addWidget(row)
            else:
                self._kpi_layout.addLayout(row)
        else:
            self._kpi_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._events_layout)
        if metrics:
            self._events_layout.addWidget(self._build_metric_list(metrics))
        else:
            self._events_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._shipments_layout)
        if metrics:
            self._shipments_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._shipments_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._positions_layout)
        if metrics:
            self._positions_layout.addWidget(self._build_metric_list(metrics))
        else:
            self._positions_layout.addWidget(self.build_empty_state(reason))

        points = _chart_points(metrics)

        self._clear_layout(self._fleet_layout)
        if points:
            donut = DonutChart(
                items=[(label, value, _ACCENTS[index % len(_ACCENTS)]) for index, (label, value) in enumerate(points)],
                center_value=str(len(points)),
                center_caption="شاخص",
            )
            donut.setMinimumSize(150, 150)
            self._fleet_layout.addWidget(donut)
        else:
            self._fleet_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._delays_layout)
        if points:
            bar = HorizontalBarChart(
                items=[(label, value, _ACCENTS[index % len(_ACCENTS)]) for index, (label, value) in enumerate(points)],
                value_suffix="",
            )
            bar.setMinimumHeight(140)
            self._delays_layout.addWidget(bar)
        else:
            self._delays_layout.addWidget(self.build_empty_state(reason))

    def _build_metric_list(self, metrics: Sequence[MetricPoint]) -> QWidget:
        """فهرست سادهٔ «عنوان ← مقدار» از شاخص‌های snapshot."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(theme.spacing.xs)

        for metric in metrics:
            row = QFrame()
            row.setObjectName("metricRow")
            row.setStyleSheet(_ROW_QSS)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(theme.spacing.sm, theme.spacing.xs, theme.spacing.sm, theme.spacing.xs)
            row_layout.setSpacing(theme.spacing.sm)

            title_label = QLabel(metric.label)
            title_label.setObjectName("metricRowTitle")
            row_layout.addWidget(title_label, 1)

            value_label = QLabel(f"{metric.value} {metric.unit}".strip())
            value_label.setObjectName("metricRowValue")
            row_layout.addWidget(value_label, 0, Qt.AlignmentFlag.AlignVCenter)

            layout.addWidget(row)
        layout.addStretch(1)
        return container

    def _build_metrics_table(self, metrics: Sequence[MetricPoint]) -> QTableWidget:
        """جدول شاخص‌های رهگیری بر پایهٔ snapshot."""
        headers = ("شاخص", "مقدار", "واحد")
        table = QTableWidget(len(metrics), len(headers))
        table.setHorizontalHeaderLabels(list(headers))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setStyleSheet(_TABLE_QSS)

        for row, metric in enumerate(metrics):
            for column, text in enumerate((metric.label, metric.value, metric.unit or "—")):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                table.setItem(row, column, item)
        return table

    # ------------------------------------------------------------------
    # کمکی‌ها
    # ------------------------------------------------------------------
    @staticmethod
    def _clear_layout(layout: QLayout) -> None:
        """حذف ویجت‌های قبلی از یک چیدمان."""
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
            elif item.layout() is not None:
                DG15DashboardView._clear_layout(item.layout())
