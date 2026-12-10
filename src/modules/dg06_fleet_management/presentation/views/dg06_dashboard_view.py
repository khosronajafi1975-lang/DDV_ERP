"""داشبورد DG06 با همان پوستهٔ داشبورد رانندگان.

فقط کارت ۰۱ و ۰۲ به فهرست و ثبت وسیله وصل است.
بقیهٔ کارت‌ها دیده می‌شوند و هنوز عملی نیستند.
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

logger = logging.getLogger("DDV_ERP.Modules.DG06.Views")

__all__ = [
    "DG06FleetManagementView",
    "FleetManagementView",
    "DG06DashboardView",
    "FleetView",
]


_SUBMODULES: tuple[tuple[str, str, str, str], ...] = (
    ("01", "وسایل نقلیه", "اطلاعات کامیون‌ها، کشنده‌ها و تریلرها", "🚛"),
    ("02", "معاینه فنی و بیمه", "ردیابی تاریخ انقضای معاینه و بیمه‌نامه‌ها", "📋"),
    ("03", "سرویس و نگهداری", "برنامه‌ریزی PM، تعویض روغن و قطعات", "🔧"),
    ("04", "ردیابی زنده (GPS)", "موقعیت جغرافیایی و سرعت ناوگان در مسیر", "🛰️"),
    ("05", "سوخت و مصرف انرژی", "ثبت حواله سوخت، سهمیه و مصرف ۱۰۰ کیلومتر", "⛽"),
    ("06", "مدیریت لاستیک", "ردیابی موقعیت، سایش و تعویض تایرها", "🛞"),
    ("07", "تخصیص راننده به ناوگان", "انطباق کشنده با راننده و مسیر فعال", "👤"),
    ("08", "حوادث و خسارات", "گزارش تصادفات، برآورد خسارت و بیمه بدنه", "⚠️"),
    ("09", "اسناد مالکیت و کارت ماشین", "تصاویر اسناد، برگ سبز و بارنامه‌ها", "📁"),
    ("10", "تجهیزات ایمنی و اطفا", "کپسول آتش‌نشانی، جعبه کمک اولیه و زنجیر چرخ", "🦺"),
    ("11", "هزینه‌های جاری خودرو", "عوارض جاده، توزین باسکول و پارکینگ", "💳"),
    ("12", "پیمانکاران تعمیرگاهی", "قرارداد نمایندگی‌ها و فاکتور سرویس‌ها", "🏢"),
    ("13", "توقیف و رفع توقیف", "ثبت شکایات پلاک، خلافی و ترخیص از پارکینگ", "🛑"),
    ("14", "استاندارد آلایندگی و کربن", "یورو ۵ و ۶، مصرف ادبلو و انتشار کربن", "🌱"),
    ("15", "گزارشات مدیریتی ناوگان", "کیفیت عملکرد، شاخص MTBF و شاخص در دسترس بودن", "📊"),
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد."""
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG06 ناموفق بود.")
        return None
    return DashboardQueryService(get_engine)


def _section_title(text: str) -> QLabel:
    label = QLabel(text)
    label.setStyleSheet(
        f"color: {theme.palette.text_primary};"
        f"font-size: {theme.typography.title}px;font-weight: 700;"
    )
    return label


def _module_badge(icon: str) -> QLabel:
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


class DG06FleetManagementView(BaseDashboardView):
    """داشبورد مدیریت ناوگان — DG06."""

    module_code = "DG06"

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

    def _build_ui(self) -> None:
        header_row = QHBoxLayout()
        header_row.setSpacing(theme.spacing.md)
        header_row.addWidget(_module_badge("🚛"))
        header_row.addWidget(
            self.build_header(
                "مدیریت ناوگان - DG06",
                "شاخص‌های واقعی ناوگان و زیرماژول‌های پایش",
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

    def refresh_metrics(self) -> None:
        snapshot = self.load_snapshot()
        self._clear_metrics()
        if snapshot is None or not snapshot.has_data:
            self._metrics_layout.addWidget(self.build_empty_state(self._unavailable_reason(snapshot)))
            return
        self._add_kpi_row(snapshot.metrics)

    @staticmethod
    def _unavailable_reason(snapshot: DashboardSnapshot | None) -> str:
        if snapshot is not None and snapshot.unavailable_reason:
            return snapshot.unavailable_reason
        return "ارائه‌دهندهٔ دادهٔ داشبورد در دسترس نیست."

    def _add_kpi_row(self, metrics) -> None:
        row = self.build_kpi_row(metrics)
        if isinstance(row, QHBoxLayout):
            self._metrics_layout.addLayout(row)
        else:
            self._metrics_layout.addWidget(row)

    def _clear_metrics(self) -> None:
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
        """فهرست و ثبت وسیله همان پنل ناوگان را باز می‌کنند."""
        if code not in {"01", "02"}:
            QMessageBox.information(self, "مدیریت ناوگان", "این زیرماژول هنوز فعال نشده است.")
            return
        try:
            try:
                from .fleet_list_view import FleetListDialog
            except ImportError:
                from src.modules.dg06_fleet_management.presentation.views.fleet_list_view import (
                    FleetListDialog,
                )
            dialog = FleetListDialog(self)
            if code == "02":
                QTimer.singleShot(0, dialog._add)
            dialog.exec()
        except Exception as exc:
            logger.exception("باز کردن فهرست ناوگان ناموفق بود.")
            QMessageBox.critical(self, "مدیریت ناوگان", str(exc))


FleetManagementView = DG06FleetManagementView
DG06DashboardView = DG06FleetManagementView
FleetView = DG06FleetManagementView
