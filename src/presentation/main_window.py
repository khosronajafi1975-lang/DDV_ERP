"""پنجرهٔ اصلی و داشبورد اجرایی سامانهٔ D.D.Vala ERP.

این ماژول تنها پوستهٔ (Shell) استاندارد سامانه است.
قانون R5 رعایت می‌شود: داشبورد اجرایی هیچ عدد ساختگی نمایش نمی‌دهد؛ داده‌ها
از DashboardQueryService خوانده می‌شوند و در نبود داده، حالت خالی نمایش داده می‌شود.
"""

from __future__ import annotations

import logging
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.presentation.dashboard_base import BaseDashboardView
from src.presentation.module_registry import (
    MAIN_MODULE,
    MODULE_BY_CODE,
    MODULES,
    load_view_class,
)
from src.presentation.styles.theme import theme
from src.presentation.widgets import KpiCard, ModuleLoadErrorView

logger = logging.getLogger("DDV_ERP.Presentation.MainWindow")

__all__ = ["ExecutiveDashboardView", "SystemSidebar", "MainWindow"]


class ExecutiveDashboardView(BaseDashboardView):
    """داشبورد اجرایی: نمای کلی وضعیت سامانه از داده‌های واقعی."""

    module_code = "DG-MAIN"

    #: هنگام کلیک روی «دسترسی سریع»، کد ماژول درخواست می‌شود.
    navigate_requested = Signal(str)

    def __init__(self, metrics_provider=None, parent=None) -> None:
        super().__init__(metrics_provider=metrics_provider, parent=parent)
        self._build()

    def _build(self) -> None:
        """ساخت چیدمان داشبورد."""
        palette = theme.palette
        self._content_layout.addWidget(
            self.build_header(
                "داشبورد اجرایی",
                "نمای کلی وضعیت سامانهٔ حمل و نقل بین‌المللی",
            )
        )

        snapshot = self.load_snapshot()
        if snapshot is None or not snapshot.has_data:
            reason = snapshot.unavailable_reason if snapshot is not None else "ارائه‌دهندهٔ داده در دسترس نیست."
            self._content_layout.addWidget(self.build_empty_state(reason))
            return

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(theme.spacing.md)
        for metric in snapshot.metrics:
            kpi_row.addWidget(
                KpiCard(title=metric.label, value=metric.value, trend_text=metric.trend_text),
                1,
            )
        self._content_layout.addLayout(kpi_row)

        panels = QHBoxLayout()
        panels.setSpacing(theme.spacing.md)

        quick_access = QFrame()
        quick_access.setObjectName("quickAccessPanel")
        quick_access.setStyleSheet(
            f"""
            QFrame#quickAccessPanel {{
                background-color: {palette.surface};
                border: 1px solid {palette.border};
                border-radius: {theme.radius.xl}px;
            }}
            QLabel#panelTitle {{
                color: {palette.text_primary};
                font-size: {theme.typography.subtitle}px;
                font-weight: 700;
            }}
            """
        )
        quick_layout = QVBoxLayout(quick_access)
        quick_layout.setContentsMargins(theme.spacing.lg, theme.spacing.lg, theme.spacing.lg, theme.spacing.lg)
        quick_layout.setSpacing(theme.spacing.sm)

        panel_title = QLabel("دسترسی سریع")
        panel_title.setObjectName("panelTitle")
        quick_layout.addWidget(panel_title)

        for entry in MODULES[1:7]:  # شش ماژول عملیاتی پس از داشبورد اصلی
            button = QPushButton(f"{entry.code} — {entry.title}")
            button.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setStyleSheet(
                f"""
                QPushButton {{
                    text-align: right;
                    padding: {theme.spacing.sm}px {theme.spacing.md}px;
                    border: 1px solid {palette.border};
                    border-radius: {theme.radius.md}px;
                    color: {palette.text_primary};
                    background-color: {palette.surface};
                    font-size: {theme.typography.caption}px;
                }}
                QPushButton:hover {{
                    border-color: {palette.sky_500};
                    color: {palette.sky_600};
                }}
                """
            )
            button.clicked.connect(lambda _checked=False, code=entry.code: self.navigate_requested.emit(code))
            quick_layout.addWidget(button)

        quick_layout.addStretch(1)
        panels.addWidget(quick_access, 1)
        self._content_layout.addLayout(panels)


class SystemSidebar(QFrame):
    """سایدبار راست‌چین ماژول‌های DG."""

    module_selected = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("systemSidebar")
        self.setFixedWidth(280)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.buttons: dict[str, QPushButton] = {}
        self._build()

    def _build(self) -> None:
        """ساخت دکمه‌های ماژول از رجیستری رسمی بدون کلید تکراری."""
        palette = theme.palette
        self.setStyleSheet(
            f"""
            QFrame#systemSidebar {{
                background-color: {palette.navy_900};
                border: none;
            }}
            """
        )

        container = QWidget()
        container.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        container.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)

        # پیمایش دقیق روی MODULES که خود شامل MAIN_MODULE در ابتدای لیست است
        for entry in MODULES:
            button = QPushButton(entry.title)
            button.setCheckable(True)
            button.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: transparent;
                    color: {palette.text_inverse};
                    text-align: right;
                    padding-right: 16px;
                    padding-left: 10px;
                    padding-top: 9px;
                    padding-bottom: 9px;
                    border-radius: {theme.radius.md}px;
                    font-size: {theme.typography.body}px;
                    font-weight: 500;
                    border: none;
                }}
                QPushButton:hover {{
                    background-color: {palette.slate_800};
                    color: {palette.text_inverse};
                }}
                QPushButton:checked {{
                    background-color: {palette.sky_600};
                    color: {palette.text_inverse};
                    font-weight: bold;
                }}
                """
            )
            button.clicked.connect(lambda _checked=False, code=entry.code: self.handle_click(code))
            layout.addWidget(button)
            self.buttons[entry.code] = button

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(
            f"""
            QScrollArea {{ border: none; background-color: {palette.navy_900}; }}
            QScrollBar:vertical {{ width: 6px; background: transparent; }}
            QScrollBar::handle:vertical {{ background: {palette.slate_700}; border-radius: 3px; }}
            """
        )
        scroll.setWidget(container)

        layout_self = QVBoxLayout(self)
        layout_self.setContentsMargins(0, 0, 0, 0)
        layout_self.addWidget(scroll)

    def handle_click(self, code: str) -> None:
        """فعال‌کردن دکمهٔ انتخاب‌شده و انتشار کد ماژول."""
        for module_code, button in self.buttons.items():
            button.setChecked(module_code == code)
        self.module_selected.emit(code)


class MainWindow(QMainWindow):
    """پنجرهٔ اصلی: سایدبار ۲۱ ماژول DG + ناحیهٔ نمایش ویو."""

    def __init__(self, db_manager: object | None = None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("D.D.Vala ERP - سامانه جامع حمل و نقل بین‌المللی")
        self.setMinimumSize(1200, 720)

        self.db_manager = db_manager
        self.stacked_widget = QStackedWidget()
        self.loaded_views: dict[str, QWidget] = {}

        self._setup_layout()

    def _setup_layout(self) -> None:
        """چیدمان اصلی پنجره."""
        palette = theme.palette
        central = QWidget()
        self.setCentralWidget(central)
        central.setStyleSheet(f"background-color: {palette.app_background};")

        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.sidebar = SystemSidebar()
        self.sidebar.module_selected.connect(self.navigate_to_module)
        root_layout.addWidget(self.sidebar)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet(
            f"""
            QScrollArea {{ border: none; background-color: {palette.app_background}; }}
            QScrollBar:vertical {{ width: 6px; background: transparent; }}
            QScrollBar::handle:vertical {{ background: {palette.slate_300}; border-radius: 3px; }}
            """
        )
        scroll_area.setWidget(self.stacked_widget)
        root_layout.addWidget(scroll_area, stretch=1)

        dashboard = ExecutiveDashboardView(metrics_provider=self._build_metrics_provider())
        dashboard.navigate_requested.connect(self.navigate_to_module)
        self.stacked_widget.addWidget(dashboard)
        self.loaded_views[MAIN_MODULE.code] = dashboard

        # فعال‌سازی اولیه دکمه داشبورد در سایدبار
        if MAIN_MODULE.code in self.sidebar.buttons:
            self.sidebar.buttons[MAIN_MODULE.code].setChecked(True)

    def _build_metrics_provider(self):
        """ساخت ارائه‌دهندهٔ دادهٔ داشبورد (در صورت امکان)."""
        try:
            from src.infrastructure.analytics.dashboard_query_service import (
                DashboardQueryService,
            )
            from src.infrastructure.database.session import sync_engine

            return DashboardQueryService(engine_factory=lambda: sync_engine)
        except Exception as exc:  # noqa: BLE001 - نبود DB نباید مانع باز شدن برنامه شود
            logger.warning("ارائه‌دهندهٔ دادهٔ داشبورد در دسترس نیست: %s", exc)
            return None

    def create_placeholder_view(self, code: str, title: str) -> QWidget:
        """ایجاد نمای جایگزین استاندارد برای ماژول‌های فاقد ویجت آماده."""
        palette = theme.palette
        panel = QFrame()
        panel.setStyleSheet(
            f"""
            QFrame {{
                background-color: {palette.surface};
                border: 1px solid {palette.border};
                border-radius: {theme.radius.xl}px;
                margin: 40px;
            }}
            """
        )
        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(theme.spacing.md)

        title_label = QLabel(f"ماژول: {title} ({code})")
        title_label.setStyleSheet(
            f"font-size: {theme.typography.title}px; font-weight: bold; color: {palette.text_primary};"
        )
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc_label = QLabel("این ماژول در ساختار سامانه ثبت شده و در حال یکپارچه‌سازی نهایی می‌باشد.")
        desc_label.setStyleSheet(f"font-size: {theme.typography.body}px; color: {palette.text_secondary};")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title_label)
        layout.addWidget(desc_label)
        return panel

    def navigate_to_module(self, code: str) -> None:
        """بارگذاری و نمایش ماژول انتخاب‌شده با مدیریت کامل خطا."""
        if code in self.loaded_views:
            self.stacked_widget.setCurrentWidget(self.loaded_views[code])
            return

        entry = MODULE_BY_CODE.get(code)
        if entry is None:
            logger.error("کد ماژول ناشناخته دریافت شد: %s", code)
            return

        try:
            view_class = load_view_class(entry)
            if view_class is not None:
                loaded_widget = view_class()
            else:
                loaded_widget = self.create_placeholder_view(entry.code, entry.title)
        except Exception as exc:  # noqa: BLE001 - نمایش خطای دقیق بدون کرش سامانه
            logger.error("خطا در ایجاد نمونه ویوی ماژول %s: %s", code, exc, exc_info=True)
            loaded_widget = ModuleLoadErrorView(entry.code, entry.title, exc)

        self.stacked_widget.addWidget(loaded_widget)
        self.loaded_views[code] = loaded_widget
        self.stacked_widget.setCurrentWidget(loaded_widget)


if __name__ == "__main__":  # pragma: no cover
    import sys

    from PySide6.QtWidgets import QApplication

    application = QApplication(sys.argv)
    window = MainWindow()
    window.showMaximized()
    sys.exit(application.exec())
