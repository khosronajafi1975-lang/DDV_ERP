"""DG17 — داشبورد مدیریت جستجوگرها.

پس از فاز ۴ (P4-01..P4-07) این ویو:

* کارت‌های KPI محلی حذف شده‌اند و از کارت مشترک
  :class:`src.presentation.widgets.KpiCard` (به‌واسطهٔ
  :meth:`src.presentation.dashboard_base.BaseDashboardView.build_kpi_row`) استفاده
  می‌شود (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ دسته‌بندی‌ها، جستجوهای اخیر و پرکاربرد فقط
  از ``DashboardQueryService`` پر می‌شود و در نبود داده حالت خالی
  (:class:`EmptyState`) نشان داده می‌شود (قانون R5).
* تنها دکمهٔ فعال، «نوسازی داده‌ها» است؛ فیلتر نام و تعداد نتایج به‌صورت واقعی
  به جدول جستجوها متصل‌اند.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLayout,
    QLineEdit,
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
from src.presentation.widgets import EmptyState, SectionCard

logger = logging.getLogger("DDV_ERP.Presentation.DG17")

__all__ = ["DG17SearchManagementDashboardView"]

_TITLE = "مدیریت جستجوگرها — DG17"
_SUBTITLE = "ایجاد، مدیریت و تعریف جستجوگرهای ذخیره‌شده برای دسترسی سریع به اطلاعات"

#: قالب‌های جستجو — شرح ثابتِ قابلیت‌ها (بدون دادهٔ ساختگی).
_SEARCH_TEMPLATES: tuple[tuple[str, str, str], ...] = (
    (
        "پرونده‌های حمل در بازهٔ زمانی",
        "جست‌وجوی پرونده‌های حمل بر اساس تاریخ، مبدأ و مقصد",
        "📄",
    ),
    (
        "گزارش سود و زیان مشتری",
        "محاسبهٔ سود و زیان بر اساس مشتری و بازهٔ زمانی",
        "📈",
    ),
    (
        "لیست فاکتورهای معوق",
        "فهرست فاکتورهای پرداخت‌نشده بر اساس سررسید",
        "🧾",
    ),
    (
        "بررسی وضعیت ناوگان",
        "وضعیت ناوگان بر اساس نوع وسیله و وضعیت فنی",
        "🚚",
    ),
)

#: گزینه‌های «تعداد نتایج پیش‌فرض» — به‌صورت واقعی بر جدول اعمال می‌شوند.
_RESULT_LIMITS: tuple[str, ...] = ("10", "25", "50", "100")

_ACCENTS: tuple[str, ...] = (
    theme.palette.sky_600,
    theme.palette.blue_600,
    theme.palette.green_600,
    theme.palette.amber_500,
    theme.palette.red_600,
    theme.palette.slate_600,
)

_PANEL_QSS = f"""
QFrame#dg17Panel {{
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
QLineEdit, QComboBox {{
    border: 1px solid {theme.palette.slate_300};
    border-radius: {theme.radius.sm}px;
    padding: {theme.spacing.xs}px;
    font-size: {theme.typography.body}px;
    color: {theme.palette.text_primary};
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


class DG17SearchManagementDashboardView(BaseDashboardView):
    """داشبورد مدیریت جستجوگرها (DG17)."""

    module_code = "DG17"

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
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG17 ناموفق بود: %s", exc)

        self._metrics: list[MetricPoint] = []
        self._kpi_layout: QVBoxLayout
        self._categories_layout: QVBoxLayout
        self._recent_layout: QVBoxLayout
        self._popular_layout: QVBoxLayout
        self._filter_input: QLineEdit
        self._limit_combo: QComboBox
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، شاخص‌ها، فهرست‌ها و تنظیمات."""
        self._content_layout.addWidget(self._build_header_row())

        kpi_area = QWidget()
        self._kpi_layout = QVBoxLayout(kpi_area)
        self._kpi_layout.setContentsMargins(0, 0, 0, 0)
        self._kpi_layout.setSpacing(theme.spacing.sm)
        self._content_layout.addWidget(kpi_area)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(theme.spacing.lg)

        categories_frame, self._categories_layout = self._build_panel("دسته‌بندی جستجوها")
        mid_row.addWidget(categories_frame, 1)

        recent_frame, self._recent_layout = self._build_recent_panel()
        mid_row.addWidget(recent_frame, 3)

        popular_frame, self._popular_layout = self._build_panel("جستجوهای پرکاربرد")
        mid_row.addWidget(popular_frame, 1)
        self._content_layout.addLayout(mid_row)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(theme.spacing.lg)
        bottom_row.addWidget(self._build_templates_panel(), 3)
        bottom_row.addWidget(self._build_settings_panel(), 2)
        self._content_layout.addLayout(bottom_row)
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
        frame.setObjectName("dg17Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)
        return frame, layout

    def _build_recent_panel(self) -> tuple[QWidget, QVBoxLayout]:
        """کارت «جستجوهای اخیر» با فیلتر نام که واقعاً جدول را محدود می‌کند."""
        frame = QFrame()
        frame.setObjectName("dg17Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("جستجوهای اخیر")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        self._filter_input = QLineEdit()
        self._filter_input.setPlaceholderText("فیلتر بر پایهٔ نام جستجوگر…")
        self._filter_input.textChanged.connect(self._on_filter_changed)
        layout.addWidget(self._filter_input)

        body = QWidget()
        self._recent_layout = QVBoxLayout(body)
        self._recent_layout.setContentsMargins(0, 0, 0, 0)
        self._recent_layout.setSpacing(theme.spacing.sm)
        layout.addWidget(body)
        return frame, self._recent_layout

    def _build_templates_panel(self) -> QWidget:
        """کارت قالب‌های جستجو (شرح ثابت، بدون دکمهٔ بی‌اثر)."""
        frame = QFrame()
        frame.setObjectName("dg17Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("قالب‌های جستجو")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        for index, (title, description, icon) in enumerate(_SEARCH_TEMPLATES):
            card = SectionCard(
                title=title,
                description=description,
                icon=icon,
                accent=_ACCENTS[index % len(_ACCENTS)],
            )
            layout.addWidget(card)
        layout.addStretch(1)
        return frame

    def _build_settings_panel(self) -> QWidget:
        """کارت تنظیمات جستجو؛ «تعداد نتایج» واقعاً به جدول اعمال می‌شود."""
        frame = QFrame()
        frame.setObjectName("dg17Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("تنظیمات جستجو")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        options = (
            "ذخیرهٔ خودکار جستجوها",
            "نمایش جستجوهای عمومی",
            "نمایش جستجوهای شخصی",
            "نمایش جستجوهای اشتراکی",
        )
        for option in options:
            checkbox = QCheckBox(option)
            checkbox.setChecked(True)
            layout.addWidget(checkbox)

        limit_row = QHBoxLayout()
        limit_label = QLabel("تعداد نتایج پیش‌فرض")
        limit_label.setStyleSheet(f"color: {theme.palette.text_secondary};font-size: {theme.typography.caption}px;")
        limit_row.addWidget(limit_label, 1)

        self._limit_combo = QComboBox()
        self._limit_combo.addItems(list(_RESULT_LIMITS))
        self._limit_combo.currentTextChanged.connect(self._on_filter_changed)
        limit_row.addWidget(self._limit_combo, 0)
        layout.addLayout(limit_row)
        layout.addStretch(1)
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
        reason = NO_DATA_AVAILABLE
        self._metrics = []
        if snapshot is not None:
            reason = snapshot.unavailable_reason or NO_DATA_AVAILABLE
            if snapshot.has_data:
                self._metrics = list(snapshot.metrics)

        self._clear_layout(self._kpi_layout)
        if self._metrics:
            row = self.build_kpi_row(self._metrics)
            if isinstance(row, QWidget):
                self._kpi_layout.addWidget(row)
            else:
                self._kpi_layout.addLayout(row)
        else:
            self._kpi_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._categories_layout)
        if self._metrics:
            self._categories_layout.addWidget(self._build_categories_table(self._metrics))
        else:
            self._categories_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._popular_layout)
        if self._metrics:
            self._popular_layout.addWidget(self._build_popular_cards(self._metrics))
        else:
            self._popular_layout.addWidget(self.build_empty_state(reason))

        self._render_recent(reason)

    def _render_recent(self, reason: str) -> None:
        """بازسازی جدول «جستجوهای اخیر» با اعمال فیلتر و سقف نتایج."""
        self._clear_layout(self._recent_layout)
        if not self._metrics:
            self._recent_layout.addWidget(self.build_empty_state(reason))
            return

        keyword = self._filter_input.text().strip()
        matches = [metric for metric in self._metrics if not keyword or keyword in metric.label]
        limit_text = self._limit_combo.currentText()
        limit = int(limit_text) if limit_text.isdigit() else len(matches)
        matches = matches[:limit]

        if not matches:
            empty = EmptyState(
                title="نتیجه‌ای یافت نشد",
                description="عبارت واردشده با هیچ‌کدام از جستجوگرهای ثبت‌شده مطابقت ندارد.",
            )
            self._recent_layout.addWidget(empty)
            return

        self._recent_layout.addWidget(self._build_recent_table(matches))

    def _on_filter_changed(self) -> None:
        """واکنش به تغییر فیلتر نام یا تعداد نتایج."""
        snapshot = self.snapshot
        reason = (
            snapshot.unavailable_reason if snapshot is not None and snapshot.unavailable_reason else NO_DATA_AVAILABLE
        )
        self._render_recent(reason)

    # ------------------------------------------------------------------
    # سازنده‌های جدول و کارت
    # ------------------------------------------------------------------
    def _build_categories_table(self, metrics: Sequence[MetricPoint]) -> QTableWidget:
        """جدول دسته‌بندی جستجوها بر پایهٔ snapshot."""
        headers = ("دسته‌بندی", "تعداد")
        table = QTableWidget(len(metrics), len(headers))
        table.setHorizontalHeaderLabels(list(headers))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setStyleSheet(_TABLE_QSS)

        for row, metric in enumerate(metrics):
            name_item = QTableWidgetItem(metric.label)
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 0, name_item)

            count_item = QTableWidgetItem(metric.value)
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 1, count_item)
        return table

    def _build_recent_table(self, metrics: Sequence[MetricPoint]) -> QTableWidget:
        """جدول جستجوهای اخیر (فیلترشده)."""
        headers = ("نام جستجوگر", "مقدار", "واحد")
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

    def _build_popular_cards(self, metrics: Sequence[MetricPoint]) -> QWidget:
        """کارت‌های جستجوهای پرکاربرد."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(theme.spacing.xs)

        for index, metric in enumerate(metrics):
            card = SectionCard(
                title=metric.label,
                description=f"{metric.value} {metric.unit}".strip(),
                badge=str(index + 1),
                accent=_ACCENTS[index % len(_ACCENTS)],
            )
            layout.addWidget(card)
        layout.addStretch(1)
        return container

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
                DG17SearchManagementDashboardView._clear_layout(item.layout())
