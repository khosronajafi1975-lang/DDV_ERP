"""D.D.Vala ERP - DG03: داشبورد مدیریت شرکا و نمایندگان.

پیش از این، فایل یک کارت زیرمجموعهٔ محلی (``PartnerSubmoduleCard``) و یک فلش
متنی داشت و هیچ منبع داده‌ای نداشت. اکنون:

* کارت‌ها از کتابخانهٔ مشترک :mod:`src.presentation.widgets` گرفته می‌شوند (R9)،
* رنگ‌ها از :mod:`src.presentation.styles.theme` خوانده می‌شوند (R7)،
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

logger = logging.getLogger("DDV_ERP.Modules.DG03.Views")

__all__ = ["DG03PartnersAgentsView", "PartnersAgentsView", "DG03DashboardView"]


#: زیرمجموعه‌های ماژول شرکا و نمایندگان — ساختار اطلاعاتی ثابت ماژول.
_SUBMODULES: tuple[tuple[str, str, str, str], ...] = (
    ("01", "شرکای تجاری", "مدیریت اطلاعات شرکای تجاری داخلی و خارجی", "👥"),
    ("02", "نمایندگان", "مدیریت نمایندگان فروش و خدمات در کشورها و مناطق مختلف", "🚩"),
    ("03", "کارگزاران و فورواردرها", "مدیریت کارگزاران حمل و نقل و فورواردهای بین‌المللی", "🌐"),
    ("04", "خطوط حمل و نقل", "مدیریت خطوط کشتیرانی، هوایی، ریلی و جاده‌ای", "🚢"),
    ("05", "شرکت‌های همکار", "مدیریت شرکت‌های همکار در زنجیره حمل و اجرا", "🤝"),
    ("06", "شبکه نمایندگی", "مدیریت ساختار شبکه نمایندگی و پوشش جغرافیایی", "🕸"),
    ("07", "قراردادها و توافقنامه‌ها", "ثبت و مدیریت قراردادها و توافقنامه‌های همکاری", "📝"),
    ("08", "ارزیابی عملکرد شرکا", "ارزیابی عملکرد شرکا و نمایندگان بر اساس KPI", "📈"),
    ("09", "کمیسیون و پورسانت", "تعریف و محاسبه کمیسیون و پورسانت شرکا و نمایندگان", "％"),
    ("10", "اعتبارسنجی شرکا", "اعتبارسنجی و رتبه‌بندی شرکا و نمایندگان", "🛡"),
    ("11", "اسناد و مدارک شرکا", "مدیریت مدارک، مجوزها و اسناد شرکا و نمایندگان", "📁"),
    ("12", "پرداخت‌ها به شرکا", "مدیریت پرداخت‌ها، تسویه حساب‌ها و حساب شرکا", "💲"),
    ("13", "ارتباطات و مکاتبات", "مدیریت مکاتبات، ایمیل‌ها و اطلاعیه‌های مرتبط با شرکا", "✉"),
    ("14", "فرصت‌های همکاری", "ثبت و پیگیری فرصت‌های همکاری جدید", "🎯"),
    ("15", "گزارش‌ها و تحلیل‌ها", "گزارش‌ها و تحلیل‌های جامع از عملکرد شرکا و نمایندگان", "📊"),
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد."""
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG03 ناموفق بود.")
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


class DG03PartnersAgentsView(BaseDashboardView):
    """داشبورد مدیریت شرکا و نمایندگان — DG03."""

    module_code = "DG03"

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
        header_row.addWidget(_module_badge("🤝"))
        header_row.addWidget(
            self.build_header(
                "مدیریت شرکا و نمایندگان - DG03",
                "شاخص‌های واقعی شرکا و زیرماژول‌های همکاری",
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
            grid.addWidget(
                SectionCard(title=title, description=description, icon=icon, badge=code),
                index // 3,
                index % 3,
            )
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


# نام‌گذاری‌های استاندارد برای ایمپورت
PartnersAgentsView = DG03PartnersAgentsView
DG03DashboardView = DG03PartnersAgentsView
