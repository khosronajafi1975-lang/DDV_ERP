from src.presentation.styles import theme_manager
"""DG19 — داشبورد مدیریت تنظیمات سیستم.

پس از فاز ۴ (P4-01..P4-07) این ویو:

* کارت‌های KPI محلی حذف شده‌اند و از کارت مشترک
  :class:`src.presentation.widgets.KpiCard` (به‌واسطهٔ
  :meth:`src.presentation.dashboard_base.BaseDashboardView.build_kpi_row`) استفاده
  می‌شود (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* مسیر مطلقِ ``D:\\DDE\\Files`` حذف شد و مسیر ذخیره‌سازی از ``config.paths``
  (``paths.storage_dir``) خوانده می‌شود (قانون R10 / P4-06).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ شماره‌های اسناد و شاخص‌ها فقط از
  ``DashboardQueryService`` می‌آیند و در نبود داده حالت خالی
  (:class:`EmptyState`) نشان داده می‌شود (قانون R5).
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
    QGridLayout,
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
from src.presentation.widgets import SectionCard

try:
    from config.paths import paths
except ImportError:  # pragma: no cover - مسیر نصب‌شدهٔ بسته
    from DDV_ERP.config.paths import paths

logger = logging.getLogger("DDV_ERP.Presentation.DG19")

__all__ = ["DG19SystemSettingsDashboardView"]

_TITLE = "مدیریت تنظیمات سیستم — DG19"
_SUBTITLE = "تنظیمات کلی سیستم، پارامترهای پیش‌فرض، قالب‌ها و گزینه‌های نرم‌افزار"

#: تنظیمات مالی پیش‌فرض (پیکربندی سامانه، نه دادهٔ عملیاتی).
_FINANCIAL_FIELDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("ارز پیش‌فرض", ("دلار آمریکا", "یورو", "درهم")),
    ("واحد پول داخلی", ("ریال", "تومان")),
    ("نرخ مالیات بر ارزش افزوده", ("۱۰٪", "۹٪")),
    ("دورهٔ مالی پیش‌فرض", ("۱۴۰۴", "۱۴۰۳")),
    ("روش گرد کردن", ("به نزدیک‌ترین ریال", "بدون گرد کردن")),
)

#: تنظیمات کاربران و دسترسی‌ها (پیکربندی سامانه).
_ACCESS_FIELDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("سطح دسترسی پیش‌فرض کاربر جدید", ("کاربر عادی", "کاربر مهمان")),
    ("دورهٔ انقضای رمز عبور", ("۹۰ روز", "۶۰ روز")),
    ("قفل خودکار پس از بی‌کاری", ("۳۰ دقیقه", "۱۵ دقیقه")),
    ("حداکثر تلاش ناموفق ورود", ("۵ بار", "۳ بار")),
)

#: تنظیمات اعلان‌ها و پیام‌ها.
_NOTIFICATION_OPTIONS: tuple[tuple[str, bool], ...] = (
    ("اعلان ایمیل عملیات مهم", True),
    ("اعلان پیامکی", True),
    ("اعلان درون‌سیستمی", True),
    ("خلاصهٔ روزانهٔ گزارش‌ها", False),
)

#: تنظیمات ظاهر و زبان.
_APPEARANCE_FIELDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("زبان سیستم", ("فارسی", "English")),
    ("تم رنگی", ("آبی (پیش‌فرض)", "تاریک", "سبز")),
    ("تراکم نمایش", ("استاندارد", "فشرده")),
    ("فونت سیستم", ("وزیر (پیش‌فرض)", "Tahoma")),
)

#: تنظیمات ذخیره‌سازی و پشتیبان‌گیری.
_BACKUP_FIELDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("زمان‌بندی پشتیبان‌گیری خودکار", ("روزانه", "هفتگی")),
    ("مدت نگهداری پشتیبان‌ها", ("۳۰ روز", "۶۰ روز")),
)

_BACKUP_OPTIONS: tuple[tuple[str, bool], ...] = (
    ("فشرده‌سازی پشتیبان‌ها", True),
    ("رمزگذاری پشتیبان‌ها", True),
)

#: عملیات سریع — شرح ثابتِ قابلیت‌ها (بدون دکمهٔ بی‌اثر).
_QUICK_ACTIONS: tuple[tuple[str, str, str], ...] = (
    ("تنظیمات سیستم", "پیکربندی کلی سامانه", "⚙️"),
    ("تنظیم شرکت", "اطلاعات هویتی شرکت", "🏢"),
    ("تنظیمات شماره‌گذاری", "الگوهای شماره‌گذاری اسناد", "🔢"),
    ("مدیریت قالب‌ها", "قالب‌های گزارش و چاپ", "🎨"),
    ("پاک‌سازی لاگ‌ها", "حذف لاگ‌های قدیمی سامانه", "🗑️"),
    ("پشتیبان‌گیری دستی", "ایجاد نسخهٔ پشتیبان", "📥"),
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
QFrame#dg19Panel {{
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
QLabel#fieldLabel {{
    color: {theme.palette.text_secondary};
    font-size: {theme.typography.caption}px;
}}
QLineEdit, QComboBox {{
    border: 1px solid {theme.palette.slate_300};
    border-radius: {theme.radius.sm}px;
    padding: {theme.spacing.xs}px;
    font-size: {theme.typography.body}px;
    color: {theme.palette.text_primary};
    background-color: {theme.palette.slate_50};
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


class DG19SystemSettingsDashboardView(BaseDashboardView):
    """داشبورد مدیریت تنظیمات سیستم (DG19)."""

    module_code = "DG19"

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
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG19 ناموفق بود: %s", exc)

        self._kpi_layout: QVBoxLayout
        self._numbering_layout: QVBoxLayout
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، شاخص‌ها و پنل‌های تنظیمات."""
        self._content_layout.addWidget(self._build_header_row())

        kpi_area = QWidget()
        self._kpi_layout = QVBoxLayout(kpi_area)
        self._kpi_layout.setContentsMargins(0, 0, 0, 0)
        self._kpi_layout.setSpacing(theme.spacing.sm)
        self._content_layout.addWidget(kpi_area)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(theme.spacing.lg)
        mid_row.addWidget(self._build_financial_panel(), 1)

        numbering_frame, self._numbering_layout = self._build_numbering_panel()
        mid_row.addWidget(numbering_frame, 1)

        mid_row.addWidget(self._build_access_panel(), 1)
        self._content_layout.addLayout(mid_row)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(theme.spacing.lg)
        bottom_row.addWidget(self._build_notifications_panel(), 1)
        bottom_row.addWidget(self._build_appearance_panel(), 1)
        bottom_row.addWidget(self._build_backup_panel(), 1)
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

    def _build_financial_panel(self) -> QWidget:
        """پنل تنظیمات مالی پیش‌فرض."""
        frame, layout = self._build_panel("تنظیمات مالی پیش‌فرض")
        self._add_field_rows(layout, _FINANCIAL_FIELDS)
        layout.addStretch(1)
        return frame

    def _build_numbering_panel(self) -> tuple[QWidget, QVBoxLayout]:
        """پنل اسناد و شماره‌گذاری — محتوا از snapshot پر می‌شود."""
        frame, layout = self._build_panel("تنظیمات اسناد و شماره‌گذاری")
        caption = QLabel("شمارهٔ بعدی اسناد از پایگاه دادهٔ عملیاتی خوانده می‌شود.")
        caption.setObjectName("panelCaption")
        layout.addWidget(caption)

        body = QWidget()
        self._numbering_layout = QVBoxLayout(body)
        self._numbering_layout.setContentsMargins(0, 0, 0, 0)
        self._numbering_layout.setSpacing(theme.spacing.sm)
        layout.addWidget(body)
        return frame, self._numbering_layout

    def _build_access_panel(self) -> QWidget:
        """پنل تنظیمات کاربران و دسترسی‌ها."""
        frame, layout = self._build_panel("تنظیمات کاربران و دسترسی‌ها")
        self._add_field_rows(layout, _ACCESS_FIELDS)

        two_factor_row = QHBoxLayout()
        two_factor_label = QLabel("ورود دو مرحله‌ای")
        two_factor_label.setObjectName("fieldLabel")
        two_factor_row.addWidget(two_factor_label, 1)
        two_factor = QCheckBox()
        two_factor.setChecked(True)
        two_factor_row.addWidget(two_factor, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(two_factor_row)
        layout.addStretch(1)
        return frame

    def _build_notifications_panel(self) -> QWidget:
        """پنل تنظیمات اعلان‌ها و پیام‌ها."""
        frame, layout = self._build_panel("تنظیمات اعلان‌ها و پیام‌ها")
        for title, checked in _NOTIFICATION_OPTIONS:
            row = QHBoxLayout()
            row.setSpacing(theme.spacing.sm)
            label = QLabel(title)
            label.setObjectName("fieldLabel")
            row.addWidget(label, 1)
            checkbox = QCheckBox()
            checkbox.setChecked(checked)
            row.addWidget(checkbox, 0, Qt.AlignmentFlag.AlignVCenter)
            layout.addLayout(row)
        layout.addStretch(1)
        return frame

    def _build_appearance_panel(self) -> QWidget:
        """پنل تنظیمات ظاهر و زبان."""
        frame, layout = self._build_panel("تنظیمات ظاهر و زبان")
        self._add_field_rows(layout, _APPEARANCE_FIELDS)

        dark_row = QHBoxLayout()
        dark_label = QLabel("حالت تاریک")
        dark_label.setObjectName("fieldLabel")
        dark_row.addWidget(dark_label, 1)
        dark_mode = QCheckBox()
        dark_row.addWidget(dark_mode, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(dark_row)
        layout.addStretch(1)
        return frame

    def _build_backup_panel(self) -> QWidget:
        """پنل ذخیره‌سازی و پشتیبان‌گیری (مسیر از ``config.paths``)."""
        frame, layout = self._build_panel("تنظیمات ذخیره‌سازی و پشتیبان")

        storage_label = QLabel("مسیر ذخیره‌سازی داده‌ها")
        storage_label.setObjectName("fieldLabel")
        layout.addWidget(storage_label)

        storage_path = QLineEdit(str(paths.storage_dir))
        storage_path.setReadOnly(True)
        storage_path.setToolTip("مسیر ذخیره‌سازی از تنظیمات پیکربندی سامانه خوانده می‌شود.")
        layout.addWidget(storage_path)

        self._add_field_rows(layout, _BACKUP_FIELDS)

        for title, checked in _BACKUP_OPTIONS:
            row = QHBoxLayout()
            row.setSpacing(theme.spacing.sm)
            label = QLabel(title)
            label.setObjectName("fieldLabel")
            row.addWidget(label, 1)
            checkbox = QCheckBox()
            checkbox.setChecked(checked)
            row.addWidget(checkbox, 0, Qt.AlignmentFlag.AlignVCenter)
            layout.addLayout(row)
        layout.addStretch(1)
        return frame

    def _build_quick_actions_panel(self) -> QWidget:
        """کارت عملیات سریع (بدون دکمهٔ بی‌اثر)."""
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
            grid.addWidget(card, index // 2, index % 2)
        layout.addLayout(grid)
        layout.addStretch(1)
        return frame

    def _build_panel(self, title: str) -> tuple[QWidget, QVBoxLayout]:
        """کارت بخش با بدنهٔ قابل‌پرکردن."""
        frame = QFrame()
        frame.setObjectName("dg19Panel")
        frame.setStyleSheet(_PANEL_QSS)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.sm)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)
        return frame, layout

    def _add_field_rows(
        self,
        layout: QVBoxLayout,
        fields: Sequence[tuple[str, tuple[str, ...]]],
    ) -> None:
        """افزودن ردیف‌های «برچسب + انتخابگر» به یک پنل."""
        for label_text, options in fields:
            row = QHBoxLayout()
            row.setSpacing(theme.spacing.sm)
            label = QLabel(label_text)
            label.setObjectName("fieldLabel")
            row.addWidget(label, 1)
            combo = QComboBox()
            combo.addItems(list(options))
            row.addWidget(combo, 0)
            layout.addLayout(row)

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

        self._clear_layout(self._numbering_layout)
        if metrics:
            self._numbering_layout.addWidget(self._build_metrics_table(metrics))
        else:
            self._numbering_layout.addWidget(self.build_empty_state(reason))

    def _build_metrics_table(self, metrics: Sequence[MetricPoint]) -> QTableWidget:
        """جدول شاخص‌های شماره‌گذاری بر پایهٔ snapshot."""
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
                DG19SystemSettingsDashboardView._clear_layout(item.layout())
