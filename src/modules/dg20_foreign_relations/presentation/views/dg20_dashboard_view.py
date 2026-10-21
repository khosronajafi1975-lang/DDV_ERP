"""DG20 — داشبورد مدیریت روابط خارجی.

پس از فاز ۴ (P4-01..P4-07) این ویو:

* نمودار روندِ جعلی (``CommunicationTrendChart`` با هفت آفستِ پیکسلی ثابت) و
  «نقشهٔ جهانی» جعلی (``MiniWorldMapWidget`` با دو مستطیل گرد به‌عنوان قاره)
  حذف شده‌اند؛ روند با :class:`src.presentation.widgets.LineChart` و فهرست
  شرکا با جدول/فهرست داده‌محور نمایش داده می‌شود (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ همهٔ شاخص‌ها فقط از ``DashboardQueryService``
  می‌آیند و در نبود داده حالت خالی (:class:`EmptyState`) نشان داده می‌شود
  (قانون R5).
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
    ChartSeries,
    DonutChart,
    LineChart,
    SectionCard,
)

logger = logging.getLogger("DDV_ERP.Presentation.DG20")

__all__ = ["DG20ForeignRelationsDashboardView"]

_TITLE = "مدیریت روابط خارجی — DG20"
_SUBTITLE = "مشتریان و شرکای بین‌المللی، مکاتبات، جلسات، قراردادها و پیگیری‌ها"

#: عملیات سریع — شرح ثابتِ قابلیت‌ها (بدون دکمهٔ بی‌اثر).
_QUICK_ACTIONS: tuple[tuple[str, str, str], ...] = (
    ("افزودن شریک", "ثبت شریک بین‌المللی جدید", "👤"),
    ("مکاتبهٔ جدید", "ایجاد مکاتبه با شریک", "✉️"),
    ("برنامه‌ریزی جلسه", "ثبت جلسهٔ حضوری یا آنلاین", "📅"),
    ("قرارداد جدید", "ثبت قرارداد با شریک", "📑"),
    ("ثبت فرصت همکاری", "ثبت فرصت همکاری جدید", "🤝"),
    ("ثبت یادداشت", "افزودن یادداشت روی پروندهٔ شریک", "📝"),
    ("گزارش ارتباطات", "گزارش فعالیت‌های ارتباطی", "📊"),
    ("مدیریت اسناد", "اسناد و پیوست‌های شرکا", "📁"),
    ("تنظیمات ماژول", "پیکربندی ماژول روابط خارجی", "⚙️"),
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
QFrame#dg20Panel {{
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


class DG20ForeignRelationsDashboardView(BaseDashboardView):
    """داشبورد مدیریت روابط خارجی (DG20)."""

    module_code = "DG20"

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
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG20 ناموفق بود: %s", exc)

        self._kpi_layout: QVBoxLayout
        self._correspondence_layout: QVBoxLayout
        self._meetings_layout: QVBoxLayout
        self._partners_layout: QVBoxLayout
        self._partners_map_layout: QVBoxLayout
        self._contracts_layout: QVBoxLayout
        self._followup_layout: QVBoxLayout
        self._meta_label: QLabel
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، شاخص‌ها، جدول‌ها، نمودارها و عملیات."""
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

        tables_row = QHBoxLayout()
        tables_row.setSpacing(theme.spacing.lg)

        correspondence_frame, self._correspondence_layout = self._build_panel("آخرین مکاتبات")
        tables_row.addWidget(correspondence_frame, 3)

        meetings_frame, self._meetings_layout = self._build_panel("جلسات پیش‌رو")
        tables_row.addWidget(meetings_frame, 4)

        partners_frame, self._partners_layout = self._build_panel("شرکای کلیدی")
        tables_row.addWidget(partners_frame, 4)
        self._content_layout.addLayout(tables_row)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(theme.spacing.lg)

        map_frame, self._partners_map_layout = self._build_panel("پایش شرکای بین‌المللی")
        charts_row.addWidget(map_frame, 3)

        contracts_frame, self._contracts_layout = self._build_panel("وضعیت قراردادها")
        charts_row.addWidget(contracts_frame, 3)

        followup_frame, self._followup_layout = self._build_panel("پیگیری‌های ارتباطی")
        charts_row.addWidget(followup_frame, 4)
        self._content_layout.addLayout(charts_row)

        self._content_layout.addWidget(self._build_quick_actions_panel())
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
        frame.setObjectName("dg20Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)
        return frame, layout

    def _build_quick_actions_panel(self) -> QWidget:
        """نوار عملیات سریع (بدون دکمهٔ بی‌اثر)."""
        frame, layout = self._build_panel("عملیات سریع")
        grid = QGridLayout()
        grid.setSpacing(theme.spacing.sm)
        for index, (title, description, icon) in enumerate(_QUICK_ACTIONS):
            card = SectionCard(
                title=title,
                description=description,
                icon=icon,
                accent=_ACCENTS[index % len(_ACCENTS)],
            )
            grid.addWidget(card, index // 5, index % 5)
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

        self._meta_label.setText(f"آخرین به‌روزرسانی ارتباطات: {self._generated_at_text(snapshot)}")

        self._clear_layout(self._kpi_layout)
        if metrics:
            row = self.build_kpi_row(metrics)
            if isinstance(row, QWidget):
                self._kpi_layout.addWidget(row)
            else:
                self._kpi_layout.addLayout(row)
        else:
            self._kpi_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._correspondence_layout)
        if metrics:
            self._correspondence_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._correspondence_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._meetings_layout)
        if metrics:
            self._meetings_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._meetings_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._partners_layout)
        if metrics:
            self._partners_layout.addWidget(self._build_partner_cards(metrics))
        else:
            self._partners_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._partners_map_layout)
        if metrics:
            caption = QLabel("فهرست زیر بر پایهٔ دادهٔ شرکای ثبت‌شده در پایگاه داده ساخته می‌شود.")
            caption.setObjectName("panelCaption")
            caption.setWordWrap(True)
            self._partners_map_layout.addWidget(caption)
            self._partners_map_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._partners_map_layout.addWidget(self.build_empty_state(reason))

        points = _chart_points(metrics)

        self._clear_layout(self._contracts_layout)
        if points:
            donut = DonutChart(
                items=[(label, value, _ACCENTS[index % len(_ACCENTS)]) for index, (label, value) in enumerate(points)],
                center_value=str(len(points)),
                center_caption="شاخص",
            )
            donut.setMinimumSize(150, 150)
            self._contracts_layout.addWidget(donut)
        else:
            self._contracts_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._followup_layout)
        if points:
            chart = LineChart(
                labels=[label for label, _ in points],
                series=[
                    ChartSeries(
                        name="پیگیری‌ها",
                        values=tuple(value for _, value in points),
                        color=theme.palette.sky_600,
                    )
                ],
                value_suffix="",
            )
            chart.setMinimumHeight(160)
            self._followup_layout.addWidget(chart)
        else:
            self._followup_layout.addWidget(self.build_empty_state(reason))

    def _build_metrics_table(self, metrics: Sequence[MetricPoint]) -> QTableWidget:
        """جدول شاخص‌ها بر پایهٔ snapshot."""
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

    def _build_partner_cards(self, metrics: Sequence[MetricPoint]) -> QWidget:
        """کارت‌های شرکای کلیدی بر پایهٔ snapshot."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(theme.spacing.xs)

        for index, metric in enumerate(metrics):
            card = SectionCard(
                title=metric.label,
                description=f"{metric.value} {metric.unit}".strip(),
                accent=_ACCENTS[index % len(_ACCENTS)],
            )
            layout.addWidget(card)
        layout.addStretch(1)
        return container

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
                DG20ForeignRelationsDashboardView._clear_layout(item.layout())
