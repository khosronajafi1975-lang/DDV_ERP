"""DG13 — داشبورد مدیریت گزارشات.

پس از فاز ۴ (P4-01..P4-07) این ویو:

* هیچ ویجت تکراری تعریف نمی‌کند؛ کارت‌ها از :mod:`src.presentation.widgets`
  و سربرگ/کارت KPI از :class:`src.presentation.dashboard_base.BaseDashboardView`
  می‌آیند (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ همهٔ شاخص‌ها فقط از ``DashboardQueryService``
  می‌آیند و در نبود داده، حالت خالی (:class:`EmptyState`) با دلیل اعلام‌شدهٔ
  snapshot نشان داده می‌شود (قانون R5).
"""

from __future__ import annotations

import logging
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
from src.presentation.widgets import SectionCard

logger = logging.getLogger("DDV_ERP.Presentation.DG13")

__all__ = ["DG13ReportsView", "ReportsDashboardView"]

_TITLE = "مدیریت گزارش‌ها — DG13"
_SUBTITLE = "طراحی، تولید و مدیریت گزارش‌های تحلیلی، مالی، عملیاتی و سفارشی"

#: دسته‌بندی‌های گزارش — شرح ثابتِ قابلیت‌ها (بدون شمارشِ ساختگی).
_REPORT_CATEGORIES: tuple[tuple[str, str, str], ...] = (
    ("گزارش‌های مالی و حسابداری", "سود و زیان، مانده بدهکاران و گردش نقدی", "📑"),
    ("گزارش‌های عملیاتی حمل و نقل", "عملکرد ناوگان، رانندگان و ترخیص", "🚛"),
    ("گزارش‌های مشتریان و فروش", "سهم مشتریان، فروش و بازگشت مشتری", "👤"),
    ("گزارش‌های گمرکی و ترخیص", "اظهارنامه، تاخیر ترخیص و هزینه‌های گمرکی", "⚙️"),
    ("گزارش‌های ناوگان و رانندگان", "میانگین زمان حمل و وضعیت فنی", "🚚"),
    ("گزارش‌های اسناد و مکاتبات", "چرخهٔ اسناد و بایگانی مکاتبات", "📄"),
    ("گزارش‌های انبار و کالا", "موجودی، گردش و کنترل کالا", "📦"),
    ("گزارش‌های مدیریتی و KPI", "شاخص‌های کلیدی عملکرد و روندها", "📊"),
)

#: ابزارهای گزارش — شرح ثابتِ قابلیت‌ها (بدون دادهٔ ساختگی).
_REPORT_ACTIONS: tuple[tuple[str, str, str], ...] = (
    ("دریافت گزارش‌ها", "دانلود گزارش‌های آماده", "📥"),
    ("اشتراک‌گذاری", "ارسال و اشتراک گزارش", "🔗"),
    ("خروجی گزارش‌ها", "قالب‌های مختلف خروجی", "📤"),
    ("زمان‌بندی گزارش", "تعریف زمان‌بندی اجرا", "🕒"),
    ("ویرایش گزارش", "ویرایش گزارش موجود", "✏️"),
    ("گزارش سفارشی", "طراحی گزارش دلخواه", "📑"),
    ("گزارش جدید", "ایجاد گزارش جدید", "➕"),
)

_ACCENTS: tuple[str, ...] = (
    theme.palette.sky_600,
    theme.palette.blue_600,
    theme.palette.green_600,
    theme.palette.amber_500,
    theme.palette.red_600,
    theme.palette.slate_600,
)

_PANEL_QSS = f"""
QFrame#dg13Panel {{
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


class DG13ReportsView(BaseDashboardView):
    """داشبورد مدیریت گزارش‌ها (DG13)."""

    module_code = "DG13"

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
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG13 ناموفق بود: %s", exc)

        self._kpi_layout: QVBoxLayout
        self._reports_layout: QVBoxLayout
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، شاخص‌ها، فهرست گزارش‌ها و ابزارها."""
        self._content_layout.addWidget(self._build_header_row())

        kpi_area = QWidget()
        self._kpi_layout = QVBoxLayout(kpi_area)
        self._kpi_layout.setContentsMargins(0, 0, 0, 0)
        self._kpi_layout.setSpacing(theme.spacing.sm)
        self._content_layout.addWidget(kpi_area)

        body = QHBoxLayout()
        body.setSpacing(theme.spacing.lg)

        reports_frame, self._reports_layout = self._build_reports_panel()
        body.addWidget(reports_frame, 5)

        body.addWidget(self._build_categories_panel(), 3)
        self._content_layout.addLayout(body)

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

    def _build_reports_panel(self) -> tuple[QWidget, QVBoxLayout]:
        """کارت «فهرست گزارش‌ها» که محتوای آن از snapshot پر می‌شود."""
        frame = QFrame()
        frame.setObjectName("dg13Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("فهرست گزارش‌ها")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        caption = QLabel("شاخص‌های گزارش از پایگاه دادهٔ عملیاتی خوانده می‌شوند.")
        caption.setObjectName("panelCaption")
        layout.addWidget(caption)
        return frame, layout

    def _build_categories_panel(self) -> QWidget:
        """کارت دسته‌بندی گزارش‌ها (شرح ثابت، بدون شمارش ساختگی)."""
        frame = QFrame()
        frame.setObjectName("dg13Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("دسته‌بندی گزارش‌ها")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        grid = QGridLayout()
        grid.setSpacing(theme.spacing.sm)
        for index, (title, description, icon) in enumerate(_REPORT_CATEGORIES):
            card = SectionCard(
                title=title,
                description=description,
                icon=icon,
                accent=_ACCENTS[index % len(_ACCENTS)],
            )
            grid.addWidget(card, index // 2, index % 2)
        layout.addLayout(grid)
        layout.addStretch(1)
        return frame

    def _build_actions_panel(self) -> QWidget:
        """نوار ابزارهای گزارش (بدون دکمه‌های بی‌اثر)."""
        frame = QFrame()
        frame.setObjectName("dg13Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("ابزارهای گزارش")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        grid = QGridLayout()
        grid.setSpacing(theme.spacing.sm)
        for index, (title, description, icon) in enumerate(_REPORT_ACTIONS):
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

        self._clear_layout(self._reports_layout)
        if metrics:
            self._reports_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._reports_layout.addWidget(self.build_empty_state(reason))

    def _build_metrics_table(self, metrics: Sequence[MetricPoint]) -> QTableWidget:
        """جدول شاخص‌های گزارش بر پایهٔ snapshot."""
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
                DG13ReportsView._clear_layout(item.layout())


# نام مستعار استاندارد
ReportsDashboardView = DG13ReportsView
