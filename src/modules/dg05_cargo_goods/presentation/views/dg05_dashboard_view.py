"""D.D.Vala ERP - DG05: داشبورد مدیریت کالا.

پیش از این، فایل یک کارت زیرمجموعهٔ محلی (``GoodsSubmoduleCard``) داشت و هیچ
منبع داده‌ای نداشت. اکنون:

* کارت‌ها از کتابخانهٔ مشترک :mod:`src.presentation.widgets` گرفته می‌شوند (R9)،
* رنگ‌ها از :mod:`src.presentation.styles.theme` خوانده می‌شوند (R7)،
* شاخص‌ها از ``DashboardQueryService`` می‌آیند و در نبود داده، ``EmptyState``
  نمایش داده می‌شود (R5)،
* کارت‌های عملیاتی به فرم‌های ثبت و مدیریت کالا متصل شده‌اند.
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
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

logger = logging.getLogger("DDV_ERP.Modules.DG05.Views")

__all__ = ["DG05CargoGoodsView", "CargoGoodsView", "DG05DashboardView", "GoodsView"]


#: زیرمجموعه‌های ماژول مدیریت کالا — ساختار اطلاعاتی ثابت ماژول.
_SUBMODULES: tuple[tuple[str, str, str, str], ...] = (
    ("01", "لیست کالاها", "مدیریت و مشاهده لیست کالاهای ثبت شده", "📋"),
    ("02", "کالاهای جدید", "ثبت اطلاعات کالاهای جدید و مشخصات پایه", "📥"),
    ("03", "گروه‌بندی کالاها", "مدیریت دسته‌بندی و گروه‌های کالا و زیرگروه‌ها", "🗂"),
    ("04", "واحدهای اندازه‌گیری", "تعریف و مدیریت واحدهای اندازه‌گیری کالا", "⚖"),
    ("05", "مشخصات فنی کالا", "مدیریت ویژگی‌ها، مشخصات و اطلاعات فنی کالاها", "📝"),
    ("06", "کدهای تعرفه (HS Code)", "مدیریت کدهای HS و تعرفه‌های گمرکی کالاها", "║▌║"),
    ("07", "برند و تولیدکننده", "مدیریت برندها، تولیدکنندگان و کشور سازنده", "🏭"),
    ("08", "بسته‌بندی کالا", "مدیریت انواع بسته‌بندی، ابعاد و مشخصات بسته‌ها", "📦"),
    ("09", "کالاهای خطرناک (DG)", "مدیریت کالاهای خطرناک و کلاس‌های خطر و الزامات حمل", "⚠️"),
    ("10", "موجودی و انبار کالا", "مدیریت موجودی، انبارها و موقعیت کالا", "🏬"),
    ("11", "تصاویر و فایل‌های کالا", "مدیریت تصاویر، فایل‌ها و مدارک مرتبط با کالا", "🖼"),
    ("12", "مستندات و گواهی‌ها", "مدیریت گواهی‌ها، مجوزها و اسناد مرتبط با کالا", "📜"),
    ("13", "تنظیمات کالا", "تنظیمات عمومی و پارامترهای مدیریت کالا", "⚙"),
    ("14", "داشبورد کالا", "نمای کلی وضعیت کالاها و شاخص‌های کلیدی", "📊"),
    ("15", "گزارش‌های کالا", "گزارش‌های تحلیلی و آماری در مورد کالاها", "📉"),
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد."""
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG05 ناموفق بود.")
        return None
    return DashboardQueryService(get_engine)


def _section_title(text: str) -> QLabel:
    """عنوان یک بخش با رنگ و اندازهٔ استاندارد."""
    label = QLabel(text)
    label.setStyleSheet(
        f"color: {theme.palette.text_primary};font-size: {theme.typography.title}px;font-weight: 700;"
    )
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


class DG05CargoGoodsView(BaseDashboardView):
    """داشبورد مدیریت کالا — DG05."""

    module_code = "DG05"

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
        header_row.addWidget(_module_badge("📦"))
        header_row.addWidget(
            self.build_header(
                "مدیریت کالا - DG05",
                "شاخص‌های واقعی کالا و زیرماژول‌های انبارداری",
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
            card = SectionCard(title=title, description=description, icon=icon, badge=code)
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            
            # اتصال رویداد کلیک ماوس کارت به کنترلر ساب‌ماژول
            card.mousePressEvent = lambda event, c=code: self._handle_card_click(event, c)

            grid.addWidget(
                card,
                index // 3,
                index % 3,
            )

        self._content_layout.addLayout(grid)
        self._content_layout.addStretch(1)

    # ------------------------------------------------------------------
    # ناوبری و تعامل با کارت‌ها
    # ------------------------------------------------------------------
    def _handle_card_click(self, event, code: str) -> None:
        """هدایت به نمای عملیاتی مربوط به کارت کلیک‌شده."""
        if event.button() != Qt.MouseButton.LeftButton:
            return

        if code == "02":
            # کارت 02: کالاهای جدید -> باز کردن دیالوگ ثبت کالای جدید
            self._open_new_goods_dialog()
        elif code == "01":
            # کارت 01: لیست کالاها -> باز کردن دیالوگ یا نمای جامع مدیریت کالا
            self._open_goods_management_view()
        else:
            logger.info("کارت ساب‌ماژول %s انتخاب شد.", code)

    def _open_new_goods_dialog(self) -> None:
        """باز کردن دیالوگ فرم ثبت کالای جدید."""
        try:
            from src.modules.dg05_cargo_goods.presentation.views.goods_management_view import (
                GoodsEditDialog,
            )
            dialog = GoodsEditDialog(parent=self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.refresh_metrics()
        except ImportError:
            logger.exception("ماژول فرم ثبت کالا (goods_management_view) یافت نشد.")

    def _open_goods_management_view(self) -> None:
        """باز کردن نمای کامل مدیریت و جدول کالاها."""
        try:
            from src.modules.dg05_cargo_goods.presentation.views.goods_management_view import (
                GoodsManagementView,
            )
            dialog = QDialog(self)
            dialog.setWindowTitle("مدیریت جامع کالاها - DG05")
            dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            dialog.resize(1150, 720)
            
            layout = QVBoxLayout(dialog)
            layout.setContentsMargins(10, 10, 10, 10)
            view = GoodsManagementView(parent=dialog)
            layout.addWidget(view)
            
            dialog.exec()
            self.refresh_metrics()
        except ImportError:
            logger.exception("ماژول نمای مدیریت کالا یافت نشد.")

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


# شناسه‌های استاندارد رجیستری مرکزی
CargoGoodsView = DG05CargoGoodsView
DG05DashboardView = DG05CargoGoodsView
GoodsView = DG05CargoGoodsView
