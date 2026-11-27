"""مرکز کنترل ماژول ناوگان حمل‌ونقل (DG06 Fleet Management Dashboard)."""
from __future__ import annotations

import logging
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QFrame,
)

from src.core.contracts.dashboard_metrics import DashboardSnapshot
from src.presentation.dashboard_base import BaseDashboardView
from src.presentation.styles.theme import theme
from src.presentation.widgets import SectionCard
from src.modules.dg06_fleet_management.presentation.views.fleet_management_view import FleetManagementView

logger = logging.getLogger("DDV_ERP.Modules.DG06.Views")

__all__ = [
    "DG06FleetManagementView",
    "FleetManagementView",
    "DG06DashboardView",
    "FleetView",
]

_SUBMODULES: list[tuple[str, str, str, str]] = [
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
]


def _default_metrics_provider() -> Optional[object]:
    try:
        from src.infrastructure.analytics.dashboard_query_service import DashboardQueryService
        from src.infrastructure.database.engine import get_engine
        return DashboardQueryService(get_engine)
    except Exception:
        logger.exception("Failed to initialize default metrics provider for DG06")
        return None


class DG06FleetManagementView(BaseDashboardView):
    """نمای اصلی داشبورد مدیریت ناوگان (DG06) با قابلیت تعامل زیرماژول‌ها."""

    module_code = "DG06"

    def __init__(self, metrics_provider: Optional[object] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(metrics_provider=metrics_provider, parent=parent)
        if self._metrics_provider is None:
            self._metrics_provider = _default_metrics_provider()

        self._metrics_host = QWidget()
        self._metrics_layout = QVBoxLayout(self._metrics_host)
        self._metrics_layout.setContentsMargins(0, 0, 0, 0)
        self._metrics_layout.setSpacing(theme.spacing.sm)
        
        self._content_layout.addWidget(self._metrics_host)

        self._build_ui()
        self.refresh_metrics()

    def _build_ui(self) -> None:
        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, theme.spacing.md)

        badge = QLabel("🚛")
        badge.setFixedSize(48, 48)
        badge.setAlignment(Qt.AlignCenter)
        badge.setStyleSheet(
            f"font-size: 24px; background-color: {theme.palette.sky_50}; "
            f"border: 1px solid {theme.palette.sky_100}; "
            f"border-radius: {theme.radius.lg}px;"
        )
        header_row.addWidget(badge)

        header_widget = self.build_header(
            "مدیریت ناوگان - DG06", 
            "شاخص‌های واقعی ناوگان و زیرماژول‌های پایش"
        )
        header_row.addWidget(header_widget)
        header_row.addStretch()

        btn_refresh = QPushButton("بازخوانی داده‌ها")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.setStyleSheet(
            f"QPushButton {{ background-color: {theme.palette.sky_600}; color: white; "
            f"border-radius: {theme.radius.md}px; padding: 8px 16px; font-weight: bold; }}"
            f"QPushButton:hover {{ background-color: {theme.palette.sky_700}; }}"
        )
        btn_refresh.clicked.connect(self.refresh_metrics)
        header_row.addWidget(btn_refresh)
        
        self._content_layout.addLayout(header_row)

        title_kpi = QLabel("شاخص‌های کلیدی عملکرد ناوگان (Real-time KPIs)")
        title_kpi.setStyleSheet(f"font-size: {theme.typography.headline}px; font-weight: bold;")
        self._content_layout.addWidget(title_kpi)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"color: {theme.palette.border}; margin-bottom: {theme.spacing.md}px;")
        self._content_layout.addWidget(line)

        title_subs = QLabel("زیرماژول‌های تخصصی مدیریت ناوگان")
        title_subs.setStyleSheet(f"font-size: {theme.typography.title}px; font-weight: bold; margin-top: {theme.spacing.lg}px;")
        self._content_layout.addWidget(title_subs)

        grid = QGridLayout()
        grid.setSpacing(theme.spacing.lg)
        
        for index, (code, sub_title, desc, icon) in enumerate(_SUBMODULES):
            card = SectionCard(
                title=sub_title,
                description=desc,
                icon=icon,
                badge=code
            )
            card.mousePressEvent = lambda event, c=code: self._handle_card_click(event, c)
            grid.addWidget(card, index // 3, index % 3)

        self._content_layout.addLayout(grid)
        self._content_layout.addStretch(1)

    def _handle_card_click(self, event, code: str) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            if code == "01":
                self._open_fleet_management()
            else:
                logger.info("Submodule triggered: [%s] - Logic not implemented yet.", code)

    def _open_fleet_management(self) -> None:
        try:
            dialog = QDialog(self)
            dialog.setWindowTitle("مدیریت اطلاعات وسایل نقلیه (DG06)")
            dialog.resize(1150, 720)
            dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

            layout = QVBoxLayout(dialog)
            layout.setContentsMargins(theme.spacing.md, theme.spacing.md, theme.spacing.md, theme.spacing.md)

            view = FleetManagementView(parent=dialog)
            layout.addWidget(view)

            dialog.exec()
            self.refresh_metrics()
        except Exception:
            logger.exception("Critical error opening FleetManagementView dialog")

    def refresh_metrics(self) -> None:
        if self._metrics_provider is None:
            return
            
        try:
            snapshot = self.load_snapshot()
            self._clear_metrics()
            
            if snapshot is None or not snapshot.has_data:
                reason = snapshot.unavailable_reason if snapshot else "داده‌ای برای نمایش وجود ندارد."
                self._metrics_layout.addWidget(self.build_empty_state(reason))
                return
            
            row_widget = self.build_kpi_row(snapshot.metrics)
            if row_widget is not None:
                self._metrics_layout.addWidget(row_widget)
                
        except Exception:
            logger.exception("Failed to refresh DG06 metrics container")

    def _clear_metrics(self) -> None:
        while self._metrics_layout.count():
            item = self._metrics_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()


FleetManagementViewAlias = DG06FleetManagementView
DG06DashboardView = DG06FleetManagementView
FleetView = DG06FleetManagementView

