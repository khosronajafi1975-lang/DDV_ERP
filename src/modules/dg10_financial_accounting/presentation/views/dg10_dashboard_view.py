"""D.D.Vala ERP - DG10: داشبورد مدیریت مالی و حسابداری.

پیش از این، فایل یک کارت زیرمجموعهٔ محلی (``FinancialSubmoduleCard``)، یک کپی
فلش (``ModernChevronRight``)، یک کارت شاخص محلی (``FinancialMetricBox``) و پنج
عدد ساختگی («۶,۷۲۰,۰۰۰,۰۰۰ مانده نقدی»، «۱۸,۷۶۰,۰۰۰,۰۰۰ پرداخت‌ها») داشت و
چیدمان آن چپ‌به‌راست (LTR) بود. اکنون:

* کارت‌ها از کتابخانهٔ مشترک :mod:`src.presentation.widgets` گرفته می‌شوند (R9)،
* رنگ‌ها از :mod:`src.presentation.styles.theme` خوانده می‌شوند (R7)،
* چیدمان کاملاً راست‌به‌چپ (RTL) است (P4-05)،
* شاخص‌ها از ``DashboardQueryService`` می‌آیند و در نبود داده، ``EmptyState``
  نمایش داده می‌شود (R5).
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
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

logger = logging.getLogger("DDV_ERP.Modules.DG10.Views")

__all__ = ["DG10FinancialAccountingView", "FinancialAccountingView", "DG10DashboardView"]


#: زیرمجموعه‌های ماژول مالی و حسابداری — ساختار اطلاعاتی ثابت ماژول.
_SUBMODULES: tuple[tuple[str, str, str, str, str], ...] = (
    ("01", "صدور فاکتور", "صدور فاکتور فروش، خرید و هزینه ریالی و ارزی", "ثبت فاکتور جدید", "📄"),
    ("02", "مدیریت دریافت ها", "ثبت و مدیریت دریافت ها از مشتریان و سایر اشخاص", "مشاهده دریافت ها", "📥"),
    ("03", "مدیریت پرداخت ها", "ثبت و مدیریت پرداخت ها به تامین کنندگان و سایر اشخاص", "مشاهده پرداخت ها", "📤"),
    ("04", "حسابداری ریالی", "ثبت اسناد حسابداری ریالی، دفتر کل معین و تفصیل", "دفتر کل ریالی", "🏛️"),
    ("05", "حسابداری ارزی", "ثبت اسناد ارزی، تبدیل ارز، تعدیل ارزی و تسعیر", "دفتر کل ارزی", "💱"),
    ("06", "دفتر کل", "مشاهده دفتر کل، معین و تفصیل به صورت استاندارد", "مشاهده دفتر کل", "📖"),
    ("07", "سود و زیان", "گزارش سود و زیان بر اساس دوره های مالی ریالی و ارزی", "مشاهده گزارش", "📊"),
    ("08", "ترازنامه", "گزارش ترازنامه و وضعیت مالی شرکت", "مشاهده گزارش", "⚖️"),
    ("09", "کدینگ مالی", "مدیریت کدهای حسابداری، مراکز هزینه و پروژه ها", "مدیریت کدینگ", "🗂️"),
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد."""
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG10 ناموفق بود.")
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


class DG10FinancialAccountingView(BaseDashboardView):
    """داشبورد مدیریت مالی و حسابداری — DG10 (راست‌به‌چپ)."""

    module_code = "DG10"

    def __init__(self, metrics_provider=None, parent=None) -> None:
        super().__init__(metrics_provider=metrics_provider, parent=parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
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
        header_row.addWidget(_module_badge("💰"))
        header_row.addWidget(
            self.build_header(
                "مدیریت مالی و حسابداری - DG10",
                "اسناد حسابداری، دریافت‌ها، پرداخت‌ها و گزارش‌های مالی",
            ),
            stretch=1,
        )
        refresh_button = QPushButton("بازخوانی داده‌ها")
        refresh_button.setStyleSheet(_button_style())
        refresh_button.clicked.connect(self.refresh_metrics)
        header_row.addWidget(refresh_button)
        self._content_layout.addLayout(header_row)

        self._content_layout.addWidget(_section_title("زیر مجموعه‌ها"))
        grid = QGridLayout()
        grid.setSpacing(theme.spacing.md)
        for index, (code, title, description, action, icon) in enumerate(_SUBMODULES):
            grid.addWidget(
                SectionCard(
                    title=title,
                    description=f"{description} — اقدام: {action}",
                    icon=icon,
                    badge=code,
                ),
                index // 3,
                index % 3,
            )
        self._content_layout.addLayout(grid)

        self._content_layout.addWidget(_section_title("خلاصه وضعیت مالی"))
        self._updated_label = QLabel()
        self._updated_label.setStyleSheet(
            f"color: {theme.palette.text_secondary};font-size: {theme.typography.caption}px;"
        )
        self._content_layout.addWidget(self._updated_label)
        self._content_layout.addWidget(self._metrics_host)
        self._content_layout.addStretch(1)

    # ------------------------------------------------------------------
    # چرخهٔ داده
    # ------------------------------------------------------------------
    def refresh_metrics(self) -> None:
        """بازخوانی snapshot و به‌روزرسانی خلاصهٔ وضعیت مالی."""
        snapshot = self.load_snapshot()
        self._clear_metrics()
        self._updated_label.setText(self._updated_text(snapshot))
        if snapshot is None or not snapshot.has_data:
            self._metrics_layout.addWidget(self.build_empty_state(self._unavailable_reason(snapshot)))
            return
        self._add_kpi_row(snapshot.metrics)

    @staticmethod
    def _updated_text(snapshot: DashboardSnapshot | None) -> str:
        """زمان واقعی به‌روزرسانی داده (بدون عدد ساختگی)."""
        if snapshot is None:
            return ""
        generated = snapshot.generated_at.astimezone()
        return f"آخرین به‌روزرسانی داده: {generated:%Y-%m-%d %H:%M:%S}"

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


# شناسه‌های استاندارد رجیستری مرکزی
FinancialAccountingView = DG10FinancialAccountingView
DG10DashboardView = DG10FinancialAccountingView
