"""DG18 — داشبورد مدیریت سطوح دسترسی.

پس از فاز ۴ (P4-01..P4-07) این ویو:

* کارت‌های KPI محلی حذف شده‌اند و از کارت مشترک
  :class:`src.presentation.widgets.KpiCard` (به‌واسطهٔ
  :meth:`src.presentation.dashboard_base.BaseDashboardView.build_kpi_row`) استفاده
  می‌شود (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ فهرست کاربران، نقش‌ها، مجوزها و گزارش فعالیت
  فقط از ``DashboardQueryService`` پر می‌شود و در نبود داده حالت خالی
  (:class:`EmptyState`) نشان داده می‌شود (قانون R5).
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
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

logger = logging.getLogger("DDV_ERP.Presentation.DG18")

__all__ = ["DG18AccessManagementDashboardView"]

_TITLE = "مدیریت سطوح دسترسی — DG18"
_SUBTITLE = "تعریف و مدیریت کاربران، نقش‌ها، مجوزها و سیاست‌های دسترسی در سامانه"

#: سیاست‌های دسترسی — وضعیت پیش‌فرض سامانه (نه دادهٔ عملیاتی).
_ACCESS_POLICIES: tuple[tuple[str, bool], ...] = (
    ("احراز هویت دو مرحله‌ای", True),
    ("قفل حساب پس از چند تلاش ناموفق", True),
    ("انقضای دوره‌ای رمز عبور", True),
    ("انقضای خودکار نشست پس از بی‌کاری", True),
)

#: عملیات سریع — شرح ثابتِ قابلیت‌ها (بدون دکمهٔ بی‌اثر).
_QUICK_ACTIONS: tuple[tuple[str, str, str], ...] = (
    ("افزودن کاربر جدید", "ایجاد کاربر و تخصیص نقش", "👤"),
    ("افزودن نقش جدید", "تعریف نقش و سطوح دسترسی", "🛡️"),
    ("افزودن مجوز جدید", "تعریف مجوز سیستمی", "🔑"),
    ("تنظیم سطح دسترسی", "اعمال سطح دسترسی کاربران", "⚙️"),
    ("کپی نقش", "ساخت نقش جدید بر پایهٔ نقش موجود", "📋"),
    ("گزارش دسترسی‌ها", "گزارش سطوح دسترسی کاربران", "📊"),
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
QFrame#dg18Panel {{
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


class DG18AccessManagementDashboardView(BaseDashboardView):
    """داشبورد مدیریت سطوح دسترسی (DG18)."""

    module_code = "DG18"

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
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG18 ناموفق بود: %s", exc)

        self._kpi_layout: QVBoxLayout
        self._users_layout: QVBoxLayout
        self._roles_layout: QVBoxLayout
        self._permissions_layout: QVBoxLayout
        self._activity_layout: QVBoxLayout
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، شاخص‌ها، کاربران/نقش‌ها/مجوزها و سیاست‌ها."""
        self._content_layout.addWidget(self._build_header_row())

        kpi_area = QWidget()
        self._kpi_layout = QVBoxLayout(kpi_area)
        self._kpi_layout.setContentsMargins(0, 0, 0, 0)
        self._kpi_layout.setSpacing(theme.spacing.sm)
        self._content_layout.addWidget(kpi_area)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(theme.spacing.lg)

        users_frame, self._users_layout = self._build_panel("کاربران سیستم")
        mid_row.addWidget(users_frame, 1)

        roles_frame, self._roles_layout = self._build_panel("نقش‌ها و سطح دسترسی")
        mid_row.addWidget(roles_frame, 1)

        permissions_frame, self._permissions_layout = self._build_panel("ساختار مجوزها")
        mid_row.addWidget(permissions_frame, 1)
        self._content_layout.addLayout(mid_row)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(theme.spacing.lg)

        bottom_row.addWidget(self._build_policies_panel(), 1)

        activity_frame, self._activity_layout = self._build_panel("گزارش فعالیت کاربران")
        bottom_row.addWidget(activity_frame, 2)

        bottom_row.addWidget(self._build_quick_actions_panel(), 1)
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
        frame.setObjectName("dg18Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)
        return frame, layout

    def _build_policies_panel(self) -> QWidget:
        """کارت سیاست‌های دسترسی (پیکربندی ثابت سامانه)."""
        frame = QFrame()
        frame.setObjectName("dg18Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("سیاست‌های دسترسی")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        for title, checked in _ACCESS_POLICIES:
            row = QHBoxLayout()
            row.setSpacing(theme.spacing.sm)
            label = QLabel(title)
            label.setStyleSheet(f"color: {theme.palette.text_secondary};font-size: {theme.typography.caption}px;")
            row.addWidget(label, 1)
            checkbox = QCheckBox()
            checkbox.setChecked(checked)
            row.addWidget(checkbox, 0, Qt.AlignmentFlag.AlignVCenter)
            layout.addLayout(row)
        layout.addStretch(1)
        return frame

    def _build_quick_actions_panel(self) -> QWidget:
        """کارت عملیات سریع (بدون دکمهٔ بی‌اثر)."""
        frame = QFrame()
        frame.setObjectName("dg18Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel("عملیات سریع")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        grid = QGridLayout()
        grid.setSpacing(theme.spacing.sm)
        for index, (title, description, icon) in enumerate(_QUICK_ACTIONS):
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

        self._clear_layout(self._users_layout)
        if metrics:
            self._users_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._users_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._roles_layout)
        if metrics:
            self._roles_layout.addWidget(self._build_metric_list(metrics))
        else:
            self._roles_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._permissions_layout)
        if metrics:
            self._permissions_layout.addWidget(self._build_metric_cards(metrics))
        else:
            self._permissions_layout.addWidget(self.build_empty_state(reason))

        self._clear_layout(self._activity_layout)
        if metrics:
            self._activity_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._activity_layout.addWidget(self.build_empty_state(reason))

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

    def _build_metric_cards(self, metrics: Sequence[MetricPoint]) -> QWidget:
        """کارت‌های کوتاه برای هر شاخص snapshot."""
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
                DG18AccessManagementDashboardView._clear_layout(item.layout())
