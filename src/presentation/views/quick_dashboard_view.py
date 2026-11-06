# -*- coding: utf-8 -*-
"""داشبورد سریع و دسترسی فوری عملیاتی سامانه جامع DDV_ERP."""

from __future__ import annotations
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QGridLayout,
    QScrollArea,
    QSizePolicy,
)

from src.presentation.styles.colors import BrandColors
from src.presentation.styles.typography import Typography
from src.presentation.responsive.breakpoint_manager import BreakpointManager, ScreenBreakpoint


class QuickStatCard(QFrame):
    """کارت شاخص آماری سریع (KPI)."""

    def __init__(self, title: str, value: str, change: str, is_positive: bool = True, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("StatCard")
        self.setStyleSheet(f"""
            QFrame#StatCard {{
                background-color: {BrandColors.BG_CARD};
                border: 1px solid {BrandColors.BORDER_LIGHT};
                border-radius: 8px;
                padding: 14px;
            }}
            QFrame#StatCard:hover {{
                border: 1px solid {BrandColors.BLUE_ACCENT};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet(f"color: {BrandColors.TEXT_MUTED}; font-size: 12px; font-weight: {Typography.WEIGHT_MEDIUM};")

        lbl_value = QLabel(value)
        lbl_value.setStyleSheet(f"color: {BrandColors.NAVY_PRIMARY}; font-size: 20px; font-weight: {Typography.WEIGHT_BOLD};")

        change_color = BrandColors.SUCCESS if is_positive else BrandColors.DANGER
        lbl_change = QLabel(change)
        lbl_change.setStyleSheet(f"color: {change_color}; font-size: 11px;")

        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        layout.addWidget(lbl_change)


class QuickActionBtn(QPushButton):
    """دکمه میانبر عملیات ثبت سریع."""

    def __init__(self, title: str, subtitle: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(54)
        self.setCursor(Qt.PointingHandCursor)
        self.setLayoutDirection(Qt.RightToLeft)
        self.setText(f"{title}\n{subtitle}")
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {BrandColors.BG_CARD};
                color: {BrandColors.TEXT_PRIMARY};
                border: 1px solid {BrandColors.BORDER_LIGHT};
                border-radius: 8px;
                padding: 6px 14px;
                text-align: right;
                font-family: {Typography.FONT_FAMILY};
                font-size: 12px;
                font-weight: {Typography.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: {BrandColors.BLUE_LIGHT};
                border: 1.5px solid {BrandColors.BLUE_ACCENT};
                color: {BrandColors.NAVY_PRIMARY};
            }}
            QPushButton:pressed {{
                background-color: #D9E8F9;
            }}
        """)


class QuickDashboardView(QWidget):
    """نمای داشبورد سریع با سایدبار و نوار بالایی اختصاصی."""

    request_main_dashboard = Signal()
    request_new_dossier = Signal()
    request_new_customer = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.RightToLeft)
        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. سایدبار راست (عرض ثابت 240 و رنگ برند #1B3458)
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)

        # 2. پنل محتوای اصلی سمت چپ
        content_wrapper = QWidget()
        content_wrapper.setStyleSheet(f"background-color: {BrandColors.BG_WINDOW};")
        content_layout = QVBoxLayout(content_wrapper)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # نوار بالا (رنگ #1F427A)
        topbar = self._create_topbar()
        content_layout.addWidget(topbar)

        # محتوای اسکرول‌شونده
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet("background: transparent;")

        inner_widget = QWidget()
        inner_widget.setLayoutDirection(Qt.RightToLeft)
        self.inner_layout = QVBoxLayout(inner_widget)
        self.inner_layout.setContentsMargins(20, 20, 20, 20)
        self.inner_layout.setSpacing(18)

        # ساخت بخش‌های بدنه
        self._build_kpi_section()
        self._build_quick_actions()
        self._build_recent_cases_table()

        self.inner_layout.addStretch()
        scroll_area.setWidget(inner_widget)
        content_layout.addWidget(scroll_area)

        main_layout.addWidget(content_wrapper, stretch=1)

    def _create_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet(f"""
            QFrame {{
                background-color: {BrandColors.NAVY_PRIMARY};
                border: none;
            }}
        """)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(12, 16, 12, 16)
        sb_layout.setSpacing(6)

        # عنوان و برند بالای سایدبار
        lbl_brand = QLabel("سامانه جامع DDV_ERP")
        lbl_brand.setAlignment(Qt.AlignCenter)
        lbl_brand.setStyleSheet(f"color: #FFFFFF; font-size: 15px; font-weight: {Typography.WEIGHT_BOLD};")
        sb_layout.addWidget(lbl_brand)

        lbl_sub = QLabel("پنل دسترسی سریع")
        lbl_sub.setAlignment(Qt.AlignCenter)
        lbl_sub.setStyleSheet("color: #94A3B8; font-size: 11px; margin-bottom: 8px;")
        sb_layout.addWidget(lbl_sub)

        # دکمه طلایی بازگشت به داشبورد اصلی
        btn_main_dash = QPushButton("بازگشت به داشبورد جامع")
        btn_main_dash.setFixedHeight(40)
        btn_main_dash.setCursor(Qt.PointingHandCursor)
        btn_main_dash.setStyleSheet(f"""
            QPushButton {{
                background-color: #2563EB;
                color: #FFFFFF;
                border-radius: 6px;
                font-weight: {Typography.WEIGHT_SEMIBOLD};
                font-size: 12px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: #1D4ED8;
            }}
        """)
        btn_main_dash.clicked.connect(self.request_main_dashboard.emit)
        sb_layout.addWidget(btn_main_dash)

        # خط جداکننده
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #334155; margin: 4px 0;")
        sb_layout.addWidget(sep)

        # منوهای سرفصل ده‌گانه طبق اولویت شما
        menu_items = [
            "مدیریت بار و محموله",
            "مدیریت ارتباط با مشتریان",
            "مدیریت شرکا و نمایندگان",
            "حمل و نقل و لجستیک",
            "مدیریت کالا و انبارداری",
            "مدیریت ناوگان",
            "مدیریت رانندگان",
            "گمرک و ترخیص",
            "اسناد و مکاتبات",
            "مالی و حسابداری",
        ]

        for item_text in menu_items:
            btn = QPushButton(f"  •  {item_text}")
            btn.setFixedHeight(34)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: #E2E8F0;
                    text-align: right;
                    padding-right: 10px;
                    border-radius: 6px;
                    font-size: 12px;
                    border: none;
                }}
                QPushButton:hover {{
                    background-color: {BrandColors.NAVY_HOVER};
                    color: #FFFFFF;
                }}
            """)
            sb_layout.addWidget(btn)

        sb_layout.addStretch()
        return sidebar

    def _create_topbar(self) -> QWidget:
        topbar = QFrame()
        topbar.setFixedHeight(56)
        topbar.setStyleSheet(f"background-color: {BrandColors.NAVY_TOPBAR}; border: none;")

        tb_layout = QHBoxLayout(topbar)
        tb_layout.setContentsMargins(20, 0, 20, 0)

        lbl_title = QLabel("میز کار عملیاتی — دسترسی سریع")
        lbl_title.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: bold;")
        tb_layout.addWidget(lbl_title)

        tb_layout.addStretch()

        lbl_user = QLabel("کاربر: راهبر ارشد سیستم  |  شیفت جاری")
        lbl_user.setStyleSheet("color: #CBD5E1; font-size: 12px;")
        tb_layout.addWidget(lbl_user)

        return topbar

    def _build_kpi_section(self) -> None:
        self.kpi_grid = QGridLayout()
        self.kpi_grid.setSpacing(12)

        cards_data = [
            ("پرونده‌های باز در جریان", "۴۲ فقره", "+۵ از هفته گذشته", True),
            ("محموله‌های در حال حرکت", "۱۸ ناوگان", "۸۵٪ در برنامه زمان‌بندی", True),
            ("ترخیص‌های در صف گمرک", "۷ محموله", "۲ مورد نیازمند تایید", False),
            ("مشتریان فعال امروز", "۱۲ طرف‌حساب", "+۳ استعلام نرخ جدید", True),
        ]

        for idx, (title, val, chg, pos) in enumerate(cards_data):
            card = QuickStatCard(title, val, chg, is_positive=pos)
            self.kpi_grid.addWidget(card, 0, idx)

        self.inner_layout.addLayout(self.kpi_grid)

    def _build_quick_actions(self) -> None:
        lbl_sec = QLabel("عملیات پرکاربرد و ثبت مستقیم")
        lbl_sec.setStyleSheet(f"color: {BrandColors.NAVY_PRIMARY}; font-size: 13px; font-weight: bold; margin-top: 6px;")
        self.inner_layout.addWidget(lbl_sec)

        actions_grid = QGridLayout()
        actions_grid.setSpacing(10)

        actions = [
            ("ثبت پرونده جدید ترخیص", "ورود به فرم پرونده و الصاق بارنامه"),
            ("تعریف مشتری جدید", "ورود اطلاعات شخص حقیقی/حقوقی"),
            ("ثبت وضعیت موقعیت کانتینر", "به‌روزرسانی آخرین لوکیشن بار"),
            ("صدور پیش‌فاکتور خدمات", "محاسبه هزینه‌های حمل و ترخیص"),
        ]

        for idx, (title, sub) in enumerate(actions):
            btn = QuickActionBtn(title, sub)
            if idx == 0:
                btn.clicked.connect(self.request_new_dossier.emit)
            elif idx == 1:
                btn.clicked.connect(self.request_new_customer.emit)
            actions_grid.addWidget(btn, 0, idx)

        self.inner_layout.addLayout(actions_grid)

    def _build_recent_cases_table(self) -> None:
        lbl_sec = QLabel("آخرین پرونده‌های جاری در دست اقدام")
        lbl_sec.setStyleSheet(f"color: {BrandColors.NAVY_PRIMARY}; font-size: 13px; font-weight: bold; margin-top: 6px;")
        self.inner_layout.addWidget(lbl_sec)

        tbl_frame = QFrame()
        tbl_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {BrandColors.BG_CARD};
                border: 1px solid {BrandColors.BORDER_LIGHT};
                border-radius: 8px;
            }}
        """)
        tbl_layout = QVBoxLayout(tbl_frame)
        tbl_layout.setContentsMargins(14, 12, 14, 12)

        header_lbl = QLabel("شماره پرونده           مشتری / صاحب کالا             نوع حمل              گمرک مقصد             وضعیت جاری")
        header_lbl.setStyleSheet(f"color: {BrandColors.TEXT_MUTED}; font-size: 11px; font-weight: bold; padding-bottom: 6px; border-bottom: 1px solid {BrandColors.BORDER_LIGHT};")
        tbl_layout.addWidget(header_lbl)

        sample_rows = [
            "DDV-1403-8821       پتروشیمی خلیج فارس          دریایی - کانتینری       شهید رجایی              در حال تخلیه و ارزیابی",
            "DDV-1403-8822       فولاد مبارکه اصفهان          جاده‌ای - ترانزیت       بازرگان                  در انتظار مجوز استاندارد",
            "DDV-1403-8823       داروسازی سینا                هوایی - اکسپرس          فرودگاه امام خمینی      ترخیص قطعی شد",
        ]

        for row in sample_rows:
            row_lbl = QLabel(row)
            row_lbl.setStyleSheet(f"color: {BrandColors.TEXT_PRIMARY}; font-size: 12px; padding: 6px 0; border-bottom: 1px dashed #F1F5F9;")
            tbl_layout.addWidget(row_lbl)

        self.inner_layout.addWidget(tbl_frame)


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import Qt

    app = QApplication.instance() or QApplication(sys.argv)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

    window = QuickDashboardView()
    window.setWindowTitle("سامانه جامع DDV_ERP - داشبورد سریع عملیاتی")
    window.resize(1366, 768)
    window.show()

    sys.exit(app.exec())
