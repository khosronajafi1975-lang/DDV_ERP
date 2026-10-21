"""D.D.Vala ERP - DG11: داشبورد مدیریت خزانه‌داری.

پیش از این، فایل سه کارت محلی (``TopKpiCard``، ``TreasuryOperationCard``،
``BottomSummaryCard``) و اعداد کاملاً ساختگی («۱۴۵,۷۸۰,۶۵۰,۰۰۰ موجودی کل
خزانه»، «۱۲,۸۵۰,۰۰۰,۰۰۰ دریافت نقدی») داشت. اکنون:

* کارت‌ها از کتابخانهٔ مشترک :mod:`src.presentation.widgets` گرفته می‌شوند (R9)،
* رنگ‌ها از :mod:`src.presentation.styles.theme` خوانده می‌شوند (R7)،
* شاخص‌ها از ``DashboardQueryService`` می‌آیند و در نبود داده، ``EmptyState``
  نمایش داده می‌شود (R5).
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.core.contracts.dashboard_metrics import DashboardSnapshot
from src.presentation.dashboard_base import BaseDashboardView
from src.presentation.styles.theme import theme
from src.presentation.widgets import SectionCard

logger = logging.getLogger("DDV_ERP.Modules.DG11.Views")

__all__ = ["DG11TreasuryView", "TreasuryDashboardView"]


#: کارت‌های عملیاتی خزانه‌داری — ساختار اطلاعاتی ثابت ماژول.
_OPERATIONS: tuple[tuple[str, str, str, str, str], ...] = (
    ("01", "ثبت دریافت نقدی", "ثبت دریافت نقدی ریالی و ارزی به همراه مشخصات کامل منبع", "ثبت جدید", "📥"),
    ("02", "ثبت پرداخت نقدی", "ثبت پرداخت نقدی ریالی و ارزی به همراه مشخصات کامل مقصد", "ثبت جدید", "📤"),
    ("03", "حساب‌های بانکی", "مدیریت حساب‌های بانکی ریالی و ارزی و مشاهده گردش حساب", "مشاهده حساب‌ها", "🏛️"),
    ("04", "صندوق‌های نقدی", "مدیریت صندوق‌های ریالی و ارزی و کنترل موجودی", "مشاهده صندوق‌ها", "🔒"),
    ("05", "انتقالات بین حساب‌ها", "انتقال وجه بین صندوق‌ها و حساب‌های بانکی", "انتقال جدید", "🔁"),
    ("06", "چک‌ها و اسناد دریافتی", "مدیریت چک‌های دریافتی و پیگیری وضعیت وصول", "مشاهده چک‌ها", "🧾"),
    ("07", "نرخ ارز و تبدیل", "نرخ ارز روز و تبدیل بین ارزها و محاسبه معادل ریالی", "مشاهده نرخ‌ها", "💱"),
    ("08", "تطبیق و مغایرت بانکی", "تطبیق گردش حساب بانکی با اسناد و دریافت‌ها و پرداخت‌ها", "تطبیق جدید", "📑"),
    ("09", "پیش‌بینی وجوه نقد", "پیش‌بینی جریان وجوه نقد و نقدینگی آتی", "مشاهده پیش‌بینی", "📈"),
    ("10", "گزارش‌های خزانه‌داری", "گزارش جریان نقدی، مانده‌ها، گردش‌ها و تحلیل نقدینگی", "مشاهده گزارش‌ها", "📊"),
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد."""
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG11 ناموفق بود.")
        return None
    return DashboardQueryService(get_engine)


def _section_title(text: str) -> QLabel:
    """عنوان یک بخش با رنگ و اندازهٔ استاندارد."""
    label = QLabel(text)
    label.setStyleSheet(f"color: {theme.palette.text_primary};font-size: {theme.typography.title}px;font-weight: 700;")
    return label


def _module_badge(icon: str) -> QLabel:
    """نشان آیکون ماژول با رنگ‌های توکن‌محور."""
    label = QLabel(icon)
    label.setFixedSize(48, 48)
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label.setStyleSheet(
        f"background-color: {theme.palette.sky_50};"
        f"border: 1px solid {theme.palette.sky_100};"
        f"border-radius: {theme.radius.lg}px;"
        f"font-size: {theme.typography.headline}px;"
    )
    return label


def _button_style() -> str:
    """استایل استاندارد دکمه‌های کنشی."""
    palette = theme.palette
    return (
        f"QPushButton {{"
        f"background-color: {palette.surface};"
        f"color: {palette.text_primary};"
        f"border: 1px solid {palette.border};"
        f"border-radius: {theme.radius.md}px;"
        f"padding: {theme.spacing.sm}px {theme.spacing.lg}px;"
        f"font-size: {theme.typography.body}px;"
        f"}}"
        f"QPushButton:hover {{"
        f"border-color: {palette.sky_500};"
        f"color: {palette.sky_700};"
        f"}}"
    )


class DG11TreasuryView(BaseDashboardView):
    """داشبورد مدیریت خزانه‌داری — DG11."""

    module_code = "DG11"

    def __init__(self, metrics_provider=None, parent=None) -> None:
        super().__init__(metrics_provider=metrics_provider, parent=parent)
        if self._metrics_provider is None:
            self._metrics_provider = _default_metrics_provider()

        self._metrics_host = QWidget()
        self._metrics_layout = QVBoxLayout(self._metrics_host)
        self._metrics_layout.setContentsMargins(0, 0, 0, 0)
        self._metrics_layout.setSpacing(theme.spacing.sm)

        self._build_ui()
        self.refresh_metrics()

    # ------------------------------------------------------------------
    # چیدمان
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        header_row = QHBoxLayout()
        header_row.setSpacing(theme.spacing.md)
        header_row.addWidget(_module_badge("🏦"))
        header_row.addWidget(
            self.build_header(
                "مدیریت خزانه‌داری - DG11",
                "جریان‌های نقدی، صندوق‌ها، حساب‌های بانکی و نقدینگی",
            ),
            stretch=1,
        )
        refresh_button = QPushButton("بازخوانی داده‌ها")
        refresh_button.setStyleSheet(_button_style())
        refresh_button.clicked.connect(self.refresh_metrics)
        header_row.addWidget(refresh_button)
        self._content_layout.addLayout(header_row)

        self._content_layout.addWidget(_section_title("شاخص‌های کلیدی"))
        self._content_layout.addWidget(self._metrics_host)

        self._content_layout.addWidget(_section_title("عملیات خزانه‌داری"))
        grid = QGridLayout()
        grid.setSpacing(theme.spacing.md)
        for index, (code, title, description, action, icon) in enumerate(_OPERATIONS):
            grid.addWidget(
                SectionCard(
                    title=title,
                    description=f"{description} — اقدام: {action}",
                    icon=icon,
                    badge=code,
                ),
                index // 5,
                index % 5,
            )
        self._content_layout.addLayout(grid)

        self._content_layout.addWidget(_section_title("خلاصه روز"))
        self._summary_host = QWidget()
        self._summary_layout = QVBoxLayout(self._summary_host)
        self._summary_layout.setContentsMargins(0, 0, 0, 0)
        self._content_layout.addWidget(self._summary_host)
        self._content_layout.addStretch(1)

    # ------------------------------------------------------------------
    # چرخهٔ داده
    # ------------------------------------------------------------------
    def refresh_metrics(self) -> None:
        """بازخوانی snapshot و به‌روزرسانی شاخص‌ها و خلاصهٔ روز."""
        snapshot = self.load_snapshot()
        self._clear_metrics()
        if snapshot is None or not snapshot.has_data:
            self._metrics_layout.addWidget(self.build_empty_state(self._unavailable_reason(snapshot)))
        else:
            self._add_kpi_row(snapshot.metrics)
        self._render_summary(snapshot)

    @staticmethod
    def _unavailable_reason(snapshot: DashboardSnapshot | None) -> str:
        """دلیل نبود داده، ترجیحاً از خود snapshot."""
        if snapshot is not None and snapshot.unavailable_reason:
            return snapshot.unavailable_reason
        return "ارائه‌دهندهٔ دادهٔ داشبورد در دسترس نیست."

    def _add_kpi_row(self, metrics) -> None:
        """افزودن ردیف کارت‌های KPI از کتابخانهٔ مشترک."""
        row = self.build_kpi_row(metrics)
        if isinstance(row, QHBoxLayout):
            self._metrics_layout.addLayout(row)
        else:
            self._metrics_layout.addWidget(row)

    def _clear_metrics(self) -> None:
        """پاک‌سازی محتوای قبلی ناحیهٔ شاخص‌ها."""
        while self._metrics_layout.count():
            item = self._metrics_layout.takeAt(0)
            child_layout = item.layout()
            if child_layout is not None:
                while child_layout.count():
                    child = child_layout.takeAt(0)
                    child_widget = child.widget()
                    if child_widget is not None:
                        child_widget.setParent(None)
                        child_widget.deleteLater()
                continue
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

    def _render_summary(self, snapshot: DashboardSnapshot | None) -> None:
        """کارت «خلاصهٔ روز» با زمان و تعداد شاخص‌های واقعی."""
        while self._summary_layout.count():
            item = self._summary_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

        palette = theme.palette
        panel = QFrame()
        panel.setObjectName("treasurySummary")
        panel.setStyleSheet(
            f"QFrame#treasurySummary {{"
            f"background-color: {palette.surface};"
            f"border: 1px solid {palette.border};"
            f"border-radius: {theme.radius.lg}px;"
            f"}}"
        )
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.md)

        if snapshot is None:
            layout.addWidget(self.build_empty_state(self._unavailable_reason(None)))
            self._summary_layout.addWidget(panel)
            return

        generated = snapshot.generated_at.astimezone()
        text = (
            f"تاریخ و ساعت سیستم: {generated:%Y-%m-%d %H:%M:%S}"
            f"   |   تعداد شاخص‌های بارگذاری‌شده: {len(snapshot.metrics)}"
        )
        if not snapshot.has_data:
            text = f"{text}   |   وضعیت: {self._unavailable_reason(snapshot)}"

        label = QLabel(text)
        label.setStyleSheet(f"color: {palette.text_secondary};font-size: {theme.typography.body}px;")
        layout.addWidget(label)
        layout.addStretch(1)
        self._summary_layout.addWidget(panel)


# نام مستعار برای سازگاری در ساختار پکیج
TreasuryDashboardView = DG11TreasuryView
