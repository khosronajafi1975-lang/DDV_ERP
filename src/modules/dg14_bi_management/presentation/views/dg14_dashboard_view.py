"""DG14 — داشبورد مدیریت هوش تجاری (BI).

پس از فاز ۴ (P4-01..P4-07) این ویو:

* نمودارهای جعلیِ ASCII و کارت‌های محلی حذف شده‌اند و به‌جای آن‌ها از
  :class:`src.presentation.widgets.DonutChart` و
  :class:`src.presentation.widgets.LineChart` استفاده می‌شود (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ کتاب مالیِ ناسازگارِ «۲۴۵٫۷۸ میلیارد»
  حذف شده و همهٔ شاخص‌ها فقط از ``DashboardQueryService`` می‌آیند؛ در نبود داده
  حالت خالی (:class:`EmptyState`) نشان داده می‌شود (قانون R5).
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
from src.presentation.widgets import ChartSeries, DonutChart, LineChart, SectionCard

logger = logging.getLogger("DDV_ERP.Presentation.DG14")

__all__ = ["DG14BIView", "BIManagementDashboardView"]

_TITLE = "مدیریت هوش تجاری — DG14"
_SUBTITLE = "تحلیل داده‌های کلیدی کسب‌وکار، شناسایی روندها و ارائهٔ بینش مدیریتی"

#: ابزارهای تحلیلی — شرح ثابتِ قابلیت‌ها (بدون دادهٔ ساختگی).
_BI_ACTIONS: tuple[tuple[str, str, str], ...] = (
    ("گزارش‌ساز هوشمند", "ایجاد گزارش سفارشی", "📊"),
    ("تحلیل پیش‌بینی", "پیش‌بینی روندها و نتایج", "📈"),
    ("مقایسهٔ دوره‌ها", "تحلیل مقایسه‌ای دوره‌ها", "📅"),
    ("تحلیل سناریو", "شبیه‌سازی سناریوهای مختلف", "🔀"),
    ("نقشه‌های تحلیلی", "تحلیل جغرافیایی داده‌ها", "🗺️"),
    ("دریافت خروجی", "خروجی Excel و PDF", "📤"),
    ("تنظیمات BI", "تنظیم شاخص‌ها و داشبوردها", "⚙️"),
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
QFrame#dg14Panel {{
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
    """عدد یک شاخص را از متن قالب‌بندی‌شدهٔ آن استخراج می‌کند.

    اگر متن شاخص عددی نباشد (مثلاً «متن» یا «—»)، ``None`` برمی‌گردد تا
    آن شاخص وارد نمودار نشود.
    """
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


class DG14BIView(BaseDashboardView):
    """داشبورد مدیریت هوش تجاری (DG14)."""

    module_code = "DG14"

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
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG14 ناموفق بود: %s", exc)

        self._kpi_layout: QVBoxLayout
        self._trend_layout: QVBoxLayout
        self._distribution_layout: QVBoxLayout
        self._ranking_layout: QVBoxLayout
        self._meta_label: QLabel
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، شاخص‌ها، نمودارها و ابزارها."""
        self._content_layout.addWidget(self._build_header_row())

        kpi_area = QWidget()
        self._kpi_layout = QVBoxLayout(kpi_area)
        self._kpi_layout.setContentsMargins(0, 0, 0, 0)
        self._kpi_layout.setSpacing(theme.spacing.sm)
        self._content_layout.addWidget(kpi_area)

        self._meta_label = QLabel("")
        self._meta_label.setStyleSheet(
            f"color: {theme.palette.text_secondary};font-size: {theme.typography.caption}px;"
        )
        self._content_layout.addWidget(self._meta_label)

        row = QHBoxLayout()
        row.setSpacing(theme.spacing.lg)

        trend_frame, self._trend_layout = self._build_panel("روند شاخص‌ها")
        row.addWidget(trend_frame, 4)

        distribution_frame, self._distribution_layout = self._build_panel("توزیع شاخص‌ها")
        row.addWidget(distribution_frame, 3)

        ranking_frame, self._ranking_layout = self._build_panel("رتبه‌بندی شاخص‌ها")
        row.addWidget(ranking_frame, 3)

        self._content_layout.addLayout(row)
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
        frame.setObjectName("dg14Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)
        return frame, layout

    def _build_actions_panel(self) -> QWidget:
        """نوار ابزارهای تحلیلی (بدون دکمه‌های بی‌اثر)."""
        frame = QFrame()
        frame.setObjectName("dg14Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("ابزارهای تحلیل")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        grid = QGridLayout()
        grid.setSpacing(theme.spacing.sm)
        for index, (title, description, icon) in enumerate(_BI_ACTIONS):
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

        self._meta_label.setText(f"آخرین به‌روزرسانی داده‌ها: {self._generated_at_text(snapshot)}")

        self._clear_layout(self._kpi_layout)
        if metrics:
            row = self.build_kpi_row(metrics)
            if isinstance(row, QWidget):
                self._kpi_layout.addWidget(row)
            else:
                self._kpi_layout.addLayout(row)
        else:
            self._kpi_layout.addWidget(self.build_empty_state(reason))

        points = _chart_points(metrics)

        self._clear_layout(self._trend_layout)
        if points:
            chart = LineChart(
                labels=[label for label, _ in points],
                series=[
                    ChartSeries(
                        name="شاخص‌ها",
                        values=tuple(value for _, value in points),
                        color=theme.palette.sky_600,
                    )
                ],
                value_suffix="",
            )
            chart.setMinimumHeight(180)
            self._trend_layout.addWidget(chart)
        else:
            self._trend_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._distribution_layout)
        if points:
            donut = DonutChart(
                items=[(label, value, _ACCENTS[index % len(_ACCENTS)]) for index, (label, value) in enumerate(points)],
                center_value=str(len(points)),
                center_caption="شاخص",
            )
            donut.setMinimumSize(160, 160)
            self._distribution_layout.addWidget(donut)
        else:
            self._distribution_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._ranking_layout)
        if metrics:
            self._ranking_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._ranking_layout.addWidget(self.build_empty_state(reason))

    def _build_metrics_table(self, metrics: Sequence[MetricPoint]) -> QTableWidget:
        """جدول رتبه‌بندی شاخص‌ها بر پایهٔ snapshot."""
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

    @staticmethod
    def _generated_at_text(snapshot: DashboardSnapshot | None) -> str:
        """زمان تولید snapshot را به‌صورت متنِ یکتا نمایش می‌دهد."""
        if snapshot is None:
            return "نامشخص"
        return snapshot.generated_at.strftime("%Y-%m-%d %H:%M:%S UTC")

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
                DG14BIView._clear_layout(item.layout())


# نام مستعار استاندارد
BIManagementDashboardView = DG14BIView
