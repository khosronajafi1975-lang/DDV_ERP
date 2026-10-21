"""DG12 — داشبورد مدیریت بانک و ارز.

پس از فاز ۴ (P4-01..P4-07) این ویو:

* هیچ ویجت تکراری تعریف نمی‌کند؛ کارت‌ها از :mod:`src.presentation.widgets`
  و سربرگ/کارت KPI از :class:`src.presentation.dashboard_base.BaseDashboardView`
  می‌آیند (قانون R9).
* هیچ hex literal ندارد؛ همهٔ رنگ‌ها از ``theme.palette`` خوانده می‌شوند (قانون R7).
* هیچ عدد ساختگی نمایش نمی‌دهد؛ شاخص‌ها فقط از ``DashboardQueryService``
  می‌آیند و در نبود داده، حالت خالی (:class:`EmptyState`) با دلیل اعلام‌شدهٔ
  snapshot نشان داده می‌شود (قانون R5).
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QPushButton,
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

logger = logging.getLogger("DDV_ERP.Presentation.DG12")

__all__ = ["DG12BankCurrencyView", "BankCurrencyDashboardView"]

_TITLE = "مدیریت بانک و ارز — DG12"
_SUBTITLE = "حساب‌های بانکی، نرخ ارز، معاملات ارزی، حوالجات و تطبیق بانک"

#: عملیات بانکی ماژول — شرح ثابتِ قابلیت‌ها (بدون هیچ عدد یا دادهٔ عملیاتی).
_BANK_OPERATIONS: tuple[tuple[str, str, str, str], ...] = (
    ("01", "حساب‌های بانکی", "ثبت و مدیریت حساب‌های بانکی ریالی و ارزی", "📄"),
    ("02", "معاملات ارزی", "ثبت و مدیریت خرید و فروش، تراز و حوالجات", "🔄"),
    ("03", "نرخ ارز و تبدیل", "ثبت و مدیریت نرخ ارز و تسعیر", "⇄"),
    ("04", "تطبیق و مغایرت بانکی", "تطبیق گردش حساب با دفاتر مالی", "🏛️"),
    ("05", "حواله‌های ارزی", "ثبت و پیگیری حوالجات وارده و صادره", "💸"),
    ("06", "گزارش‌های بانکی و ارزی", "گزارش مانده، گردش، تطبیق و معاملات", "📊"),
    ("07", "چک‌ها و ضمانت‌نامه‌ها", "مدیریت چک‌ها، ضمانت‌نامه‌ها و اعتبارات", "📑"),
    ("08", "تنظیمات بانک و ارز", "تعریف بانک‌ها، شعب، کارمزدها و تنظیمات", "⚙️"),
)

#: رنگ‌های تأکیدی چرخشی برای کارت‌های عملیات (همه از توکن‌های طراحی).
_ACCENTS: tuple[str, ...] = (
    theme.palette.sky_600,
    theme.palette.blue_600,
    theme.palette.green_600,
    theme.palette.amber_500,
    theme.palette.red_600,
    theme.palette.slate_600,
)

_PANEL_QSS = f"""
QFrame#dg12Panel {{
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
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت تنبل می‌سازد.

    ساخت موتور و سرویس در لحظهٔ import انجام نمی‌شود تا بارگذاری ویو
    هرگز به در دسترس بودن پایگاه داده وابسته نباشد.
    """
    from src.infrastructure.analytics.dashboard_query_service import DashboardQueryService
    from src.infrastructure.database.engine import get_engine

    return DashboardQueryService(get_engine)


class DG12BankCurrencyView(BaseDashboardView):
    """داشبورد مدیریت بانک و ارز (DG12)."""

    module_code = "DG12"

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
                logger.warning("ساخت ارائه‌دهندهٔ دادهٔ DG12 ناموفق بود: %s", exc)

        self._kpi_layout: QVBoxLayout
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # ساخت رابط کاربری
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """ساخت اسکلت داشبورد: سربرگ، ردیف شاخص‌ها و کارت‌های عملیات."""
        self._content_layout.addWidget(self._build_header_row())

        kpi_area = QWidget()
        self._kpi_layout = QVBoxLayout(kpi_area)
        self._kpi_layout.setContentsMargins(0, 0, 0, 0)
        self._kpi_layout.setSpacing(theme.spacing.sm)
        self._content_layout.addWidget(kpi_area)

        self._content_layout.addWidget(self._build_operations_grid())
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

    def _build_operations_grid(self) -> QWidget:
        """شبکهٔ کارت‌های عملیات بانکی."""
        frame = QFrame()
        frame.setObjectName("dg12Panel")
        frame.setStyleSheet(_PANEL_QSS)

        outer = QVBoxLayout(frame)
        outer.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        outer.setSpacing(theme.spacing.md)

        heading = QLabel("عملیات بانک و ارز")
        heading.setObjectName("panelHeading")
        outer.addWidget(heading)

        grid = QGridLayout()
        grid.setSpacing(theme.spacing.md)
        for index, (code, title, description, icon) in enumerate(_BANK_OPERATIONS):
            card = SectionCard(
                title=title,
                description=description,
                icon=icon,
                badge=code,
                accent=_ACCENTS[index % len(_ACCENTS)],
            )
            grid.addWidget(card, index // 4, index % 4)
        outer.addLayout(grid)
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
                DG12BankCurrencyView._clear_layout(item.layout())


# نام مستعار استاندارد جهت فراخوانی
BankCurrencyDashboardView = DG12BankCurrencyView
