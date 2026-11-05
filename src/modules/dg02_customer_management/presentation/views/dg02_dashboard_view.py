# -*- coding: utf-8 -*-
"""D.D.Vala ERP - DG02: داشبورد مدیریت ارتباط با مشتریان (CRM).

پیش از این، این ویو یک کارت KPI محلی با پنج عدد کاملاً ساختگی («۱,۲۴۸ مشتری»،
«۱۲۸ قرارداد»، «۲۴۰ ارتباط») و ۱۵ کارت زیرمجموعهٔ محلی داشت. اکنون:

* همهٔ ویجت‌ها از کتابخانهٔ مشترک :mod:`src.presentation.widgets` گرفته می‌شوند
  (قانون R9)،
* همهٔ رنگ‌ها از توکن‌های طراحی :mod:`src.presentation.styles.theme` می‌آیند
  (قانون R7)،
* همهٔ اعداد از ``DashboardQueryService`` می‌آیند و در نبود داده، ``EmptyState``
  با دلیل واقعی نمایش داده می‌شود (قانون R5).
"""

from __future__ import annotations

import logging
from typing import Optional, Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QStackedWidget,
    QFrame,
)

from src.core.contracts.dashboard_metrics import DashboardSnapshot
from src.presentation.dashboard_base import BaseDashboardView
from src.presentation.styles.theme import theme
from src.presentation.widgets import SectionCard

# تلاش برای لود امن ویوی جدول مدیریت مشتریان
try:
    from src.modules.dg02_crm.views.customer_management_view import CustomerManagementView as CustomerTableView
except ImportError:
    try:
        from .customer_management_view import CustomerManagementView as CustomerTableView
    except ImportError:
        CustomerTableView = None

logger = logging.getLogger("DDV_ERP.Modules.DG02.Views")

__all__ = ["DG02CustomerManagementView", "CRMView", "CustomerManagementView"]


#: زیرمجموعه‌های ماژول CRM — ساختار اطلاعاتی ثابت ماژول (بدون دادهٔ ساختگی).
_SUBMODULES: tuple[tuple[str, str, str, str], ...] = (
    ("01", "مشتریان", "مدیریت اطلاعات اشخاص حقیقی و حقوقی، طبقه‌بندی و سطح‌بندی مشتریان", "👥"),
    ("02", "ارتباطات و تاریخچه", "ثبت و پیگیری تمامی تماس‌ها، ایمیل‌ها، جلسات و مکاتبات با مشتریان", "📞"),
    ("03", "فرصت‌های فروش", "مدیریت فرصت‌های فروش از مرحله ایجاد تا تبدیل به قرارداد", "🎯"),
    ("04", "قراردادها", "ثبت و مدیریت قراردادها و توافقات با مشتریان", "📋"),
    ("05", "پیش فاکتورها و پیشنهادها", "ایجاد و مدیریت پیشنهادهای قیمت و پیش فاکتورها", "📄"),
    ("06", "فاکتورها", "مدیریت فاکتورها و وضعیت پرداخت مشتریان", "💳"),
    ("07", "خدمات به مشتری", "مدیریت درخواست‌ها، شکایات و پیگیری خدمات مشتریان", "🎧"),
    ("08", "سطح‌بندی مشتریان", "تعریف سطوح و گروه‌بندی مشتریان بر اساس معیارهای مختلف", "👤"),
    ("09", "تحلیل مشتریان", "تحلیل رفتار، خرید و ارزش طول عمر مشتریان (CLV)", "📊"),
    ("10", "وظایف و پیگیری‌ها", "مدیریت کمپین‌ها، ایمیل مارکتینگ و فعالیت‌های تبلیغاتی", "📢"),
    ("11", "فعالیت‌های بازاریابی", "مدیریت وظایف مرتبط با مشتریان و یادآوری‌ها", "📋"),
    ("12", "اسناد و پیوست‌ها", "مدیریت اسناد، فایل‌ها و پیوست‌های مرتبط با هر مشتری", "📁"),
    ("13", "گزارش‌های CRM", "گزارش‌های جامع از عملکرد فروش و رضایت مشتریان", "📈"),
    ("14", "داشبورد CRM", "تعریف فیلدهای سفارشی، مراحل فروش و تنظیمات ارتباطات", "⚙"),
    ("15", "تنظیمات CRM", "نمای کلی KPIها و شاخص‌های کلیدی ارتباط با مشتریان", "🎛"),
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد.

    در صورت در دسترس نبودن لایهٔ پایگاه داده، ``None`` برگردانده می‌شود تا
    داشبورد به‌جای عدد ساختگی، حالت «بدون داده» را نشان دهد (قانون R5).
    """
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG02 ناموفق بود.")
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


class ClickableSectionCard(SectionCard):
    """کارت بخش با قابلیت دریافت رویداد کلیک برای ناوبری."""
    clicked = Signal(str)

    def __init__(self, title: str, description: str, icon: str, badge: str, parent: Optional[QWidget] = None):
        super().__init__(title=title, description=description, icon=icon, badge=badge, parent=parent)
        self.code = badge
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.code)
        super().mousePressEvent(event)


class DG02CustomerManagementView(BaseDashboardView):
    """داشبورد مدیریت ارتباط با مشتریان (CRM) — DG02."""

    module_code = "DG02"
    navigation_requested = Signal(str)
    record_submitted = Signal(str, dict)

    def __init__(self, metrics_provider=None, parent=None) -> None:
        super().__init__(metrics_provider=metrics_provider, parent=parent)
        if self._metrics_provider is None:
            self._metrics_provider = _default_metrics_provider()

        # ساخت لایه پشته‌ای درون کانتینر محتوای اصلی BaseDashboardView
        self._stack = QStackedWidget()
        self._dashboard_container = QWidget()
        self._dashboard_layout = QVBoxLayout(self._dashboard_container)
        self._dashboard_layout.setContentsMargins(0, 0, 0, 0)
        self._dashboard_layout.setSpacing(theme.spacing.md)

        self._metrics_host = QWidget()
        self._metrics_layout = QVBoxLayout(self._metrics_host)
        self._metrics_layout.setContentsMargins(0, 0, 0, 0)
        self._metrics_layout.setSpacing(theme.spacing.sm)

        # ساختار UI داشبورد
        self._build_dashboard_ui()

        # ساخت صفحه مدیریت مشتریان (زیرسیستم 01)
        self._customer_page_container = self._build_customer_management_page()

        # افزودن به StackedWidget
        self._stack.addWidget(self._dashboard_container)       # صفحه 0: داشبورد اصلی
        self._stack.addWidget(self._customer_page_container)   # صفحه 1: جدول و فرم مشتریان

        # افزودن پشته به محتوای اصلی BaseDashboardView
        self._content_layout.addWidget(self._stack)

        self.refresh_metrics()

    # ------------------------------------------------------------------
    # چیدمان داشبورد
    # ------------------------------------------------------------------
    def _build_dashboard_ui(self) -> None:
        header_row = QHBoxLayout()
        header_row.setSpacing(theme.spacing.md)
        header_row.addWidget(_module_badge("👥"))
        header_row.addWidget(
            self.build_header(
                "DG02 - مدیریت ارتباط با مشتریان (CRM)",
                "شاخص‌های واقعی مشتریان و زیرماژول‌های CRM",
            ),
            stretch=1,
        )

        # دکمه میانبر ورود مستقیم به مدیریت مشتریان
        btn_manage_customers = QPushButton("مدیریت مشتریان (01)")
        btn_manage_customers.setStyleSheet(_button_style())
        btn_manage_customers.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_manage_customers.clicked.connect(self._open_customer_management)
        header_row.addWidget(btn_manage_customers)

        refresh_button = QPushButton("بازخوانی داده‌ها")
        refresh_button.setStyleSheet(_button_style())
        refresh_button.clicked.connect(self.refresh_metrics)
        header_row.addWidget(refresh_button)
        self._dashboard_layout.addLayout(header_row)

        self._dashboard_layout.addWidget(_section_title("شاخص‌های کلیدی"))
        self._dashboard_layout.addWidget(self._metrics_host)

        self._dashboard_layout.addWidget(_section_title("زیر مجموعه‌ها"))
        grid = QGridLayout()
        grid.setSpacing(theme.spacing.md)
        for index, (code, title, description, icon) in enumerate(_SUBMODULES):
            card = ClickableSectionCard(title=title, description=description, icon=icon, badge=code)
            card.clicked.connect(self._handle_submodule_click)
            grid.addWidget(
                card,
                index // 4,
                index % 4,
            )
        self._dashboard_layout.addLayout(grid)
        self._dashboard_layout.addStretch(1)

    # ------------------------------------------------------------------
    # چیدمان صفحه زیرمجموعه مشتریان (01)
    # ------------------------------------------------------------------
    def _build_customer_management_page(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(theme.spacing.sm)

        # هدر اختصاصی برگشت به داشبورد
        nav_bar = QHBoxLayout()
        nav_bar.setContentsMargins(theme.spacing.xs, theme.spacing.xs, theme.spacing.xs, theme.spacing.xs)
        btn_back = QPushButton("← بازگشت به داشبورد CRM")
        btn_back.setStyleSheet(_button_style())
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.clicked.connect(self.show_dashboard)
        nav_bar.addWidget(btn_back)
        nav_bar.addStretch()

        layout.addLayout(nav_bar)

        # لود ویجت جدول مدیریت مشتریان
        if CustomerTableView is not None:
            self._customer_view = CustomerTableView()
            if hasattr(self._customer_view, "record_submitted"):
                self._customer_view.record_submitted.connect(self.record_submitted.emit)
            layout.addWidget(self._customer_view, 1)
        else:
            empty_msg = QLabel("ویوی CustomerManagementView یافت نشد یا در دسترس نیست.")
            empty_msg.setStyleSheet(f"color: {theme.palette.text_secondary}; padding: 20px;")
            layout.addWidget(empty_msg)

        return container

    # ------------------------------------------------------------------
    # هدایت و رویدادهای کلیک
    # ------------------------------------------------------------------
    def _handle_submodule_click(self, code: str) -> None:
        """پردازش کلیک روی کارت‌های ۱۵‌گانه CRM."""
        self.navigation_requested.emit(f"DG02-{code}")
        if code == "01":
            self._open_customer_management()
        else:
            logger.info("زیرماژول DG02-%s انتخاب شد.", code)

    def _open_customer_management(self) -> None:
        """انتقال به صفحه مدیریت مشتریان."""
        self._stack.setCurrentIndex(1)

    def show_dashboard(self) -> None:
        """بازگشت به نمای اصلی داشبورد."""
        self._stack.setCurrentIndex(0)

    # ------------------------------------------------------------------
    # چرخهٔ داده
    # ------------------------------------------------------------------
    def refresh_metrics(self) -> None:
        """بازخوانی snapshot و به‌روزرسانی ناحیهٔ شاخص‌های کلیدی."""
        snapshot = self.load_snapshot()
        self._clear_metrics()
        if snapshot is None or not snapshot.has_data:
            self._metrics_layout.addWidget(self.build_empty_state(self._unavailable_reason(snapshot)))
            return
        self._add_kpi_row(snapshot.metrics)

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


# نام‌گذاری‌های استاندارد برای ایمپورت
CRMView = DG02CustomerManagementView
CustomerManagementView = DG02CustomerManagementView
