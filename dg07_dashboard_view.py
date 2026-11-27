"""D.D.Vala ERP - DG07: داشبورد مدیریت رانندگان.

پیش از این، فایل یک کارت زیرمجموعهٔ محلی (``DriverSubmoduleCard``) و یک کپی
فلش (``ModernChevronLeft``) داشت و هیچ منبع داده‌ای نداشت. اکنون:

* کارت‌ها از کتابخانهٔ مشترک :mod:`src.presentation.widgets` گرفته می‌شوند (R9)،
* رنگ‌ها از :mod:`src.presentation.styles.theme` خوانده می‌شوند (R7)،
* شاخص‌ها از ``DashboardQueryService`` می‌آیند و در نبود داده، ``EmptyState``
  نمایش داده می‌شود (R5).
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.core.contracts.dashboard_metrics import DashboardSnapshot
from src.presentation.dashboard_base import BaseDashboardView
from src.presentation.styles.theme import theme
from src.presentation.widgets import SectionCard

logger = logging.getLogger("DDV_ERP.Modules.DG07.Views")

__all__ = [
    "DG07DriverManagementView",
    "DriverManagementView",
    "DG07DashboardView",
    "DriversView",
]


#: زیرمجموعه‌های ماژول مدیریت رانندگان — ساختار اطلاعاتی ثابت ماژول.
_SUBMODULES: tuple[tuple[str, str, str, str], ...] = (
    ("01", "فهرست رانندگان", "مشاهده و مدیریت اطلاعات کلیه رانندگان", "👤"),
    ("02", "ثبت راننده جدید", "ثبت اطلاعات هویتی، تماس و اطلاعات پایه راننده", "👤⁺"),
    ("03", "مدارک و گواهینامه‌ها", "مدیریت مدارک، گواهینامه‌ها و تاریخ اعتبار", "📑"),
    ("04", "وضعیت پوشش بیمه‌ای", "مدیریت بیمه‌های شخص ثالث، تامین اجتماعی و بیمه تکمیلی", "🛡️"),
    ("05", "سوابق فعالیت و ماموریت‌ها", "تاریخچه ماموریت‌ها، مسیرها و عملکرد راننده", "📋"),
    ("06", "ناوگان و تخصیص خودرو", "مدیریت تخصیص خودروها و تریلرها به رانندگان", "🚚"),
    ("07", "ارزیابی و امتیازدهی", "ارزیابی عملکرد رانندگان و سیستم امتیازدهی", "⭐"),
    ("08", "سوابق تخلفات و حوادث", "ثبت و پیگیری تخلفات، حوادث و گزارش‌های انضباطی", "⚠️"),
    ("09", "پرداخت‌ها و تسویه حساب", "مدیریت پرداخت‌ها، دستمزدها و تسویه حساب رانندگان", "👛"),
    ("10", "برنامه کاری و شیفت‌ها", "برنامه‌ریزی کاری، شیفت‌ها و زمان‌بندی رانندگان", "📅"),
    ("11", "سلامت و معاینات پزشکی", "مدیریت معاینات دوره‌ای و گواهی سلامت", "🩺"),
    ("12", "مهارت‌ها و دوره‌های آموزشی", "ثبت دوره‌های آموزشی و گواهینامه‌های مهارتی رانندگان", "🎓"),
    ("13", "هشدارها و یادآورها", "یادآوری تمدید مدارک، بیمه‌ها و معاینات دوره‌ای", "🔔"),
    ("14", "گزارش‌ها و تحلیل‌ها", "گزارش‌های تحلیلی عملکرد، هزینه‌ها و فعالیت رانندگان", "📊"),
    ("15", "تنظیمات رانندگان", "تعریف سطوح دسترسی، نقش‌ها و تنظیمات مرتبط", "⚙️"),
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد."""
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG07 ناموفق بود.")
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
    activated = Signal(str)

    def __init__(self, code: str, title: str, description: str, icon: str, badge: str) -> None:
        super().__init__(title=title, description=description, icon=icon, badge=badge)
        self._code = code
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pass_clicks_through()

    def _pass_clicks_through(self) -> None:
        """برچسب‌های داخل کارت کلیک را نبلعند."""
        for child in self.findChildren(QWidget):
            child.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

    def showEvent(self, event) -> None:
        self._pass_clicks_through()
        super().showEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.activated.emit(self._code)
            event.accept()
            return
        super().mouseReleaseEvent(event)


class DG07DriverManagementView(BaseDashboardView):
    """داشبورد مدیریت رانندگان — DG07."""

    module_code = "DG07"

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
        header_row.addWidget(_module_badge("👨‍✈️"))
        header_row.addWidget(
            self.build_header(
                "مدیریت رانندگان - DG07",
                "شاخص‌های واقعی رانندگان و زیرماژول‌های ارزیابی",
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

        self._content_layout.addWidget(_section_title("زیر مجموعه‌ها"))
        grid = QGridLayout()
        grid.setSpacing(theme.spacing.md)
        for index, (code, title, description, icon) in enumerate(_SUBMODULES):
            card = ClickableSectionCard(
                code=code, title=title, description=description, icon=icon, badge=code,
            )
            card.activated.connect(self._open_submodule)
            grid.addWidget(card, index // 3, index % 3)
        self._content_layout.addLayout(grid)
        self._content_layout.addStretch(1)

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



    def _open_submodule(self, code: str) -> None:
        """فهرست و ثبت راننده همان پنل رانندگان را باز می‌کنند."""
        if code not in {"01", "02"}:
            QMessageBox.information(self, "مدیریت رانندگان", "این زیرماژول هنوز فعال نشده است.")
            return
        try:
            try:
                from .driver_list_view import DriverListDialog
            except ImportError:
                from src.modules.dg07_driver_management.presentation.views.driver_list_view import (
                    DriverListDialog,
                )
            dialog = DriverListDialog(self)
            if code == "02":
                QTimer.singleShot(0, dialog._open)
            dialog.exec()
        except Exception as exc:
            logger.exception("باز کردن پنل رانندگان ناموفق بود.")
            QMessageBox.critical(self, "مدیریت رانندگان", str(exc))


# نام‌گذاری‌های استاندارد برای یکپارچه‌سازی در MainWindow
DriverManagementView = DG07DriverManagementView
DG07DashboardView = DG07DriverManagementView
DriversView = DG07DriverManagementView
