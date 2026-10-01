from __future__ import annotations

import logging
from typing import Dict

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.infrastructure.database.lifecycle import DatabaseManager
from src.domains.shipment.repository import ShipmentRepository
from src.domains.shipment.inquiry_service import InquiryService

from src.presentation.viewmodels.inquiry_form_vm import InquiryFormViewModel
from src.presentation.views.inquiry_create_view import InquiryCreateView
from src.presentation.views.main_dashboard_view import MainDashboardView

logger = logging.getLogger("DDV_ERP.Modules.Dashboard.Shell")


class DashboardShell(QWidget):
    """
    پوسته اصلی سیستم D.D.Vala ERP:
    - سایدبار و هدر بالا: آبی اداری (#0A2540)
    - بدنه محتوا: سفید اداری روشن (#F8FAFC)
    """

    def __init__(self, db_manager: DatabaseManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager

        # تزریق وابستگی‌ها
        shipment_repo = ShipmentRepository(session_factory=self.db_manager.session_factory)
        self.inquiry_service = InquiryService(repository=shipment_repo)

        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._nav_buttons: Dict[str, QPushButton] = {}

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ۱. سایدبار راست (آبی اداری)
        self._sidebar = self._build_sidebar()
        root.addWidget(self._sidebar)

        # ۲. بخش سمت چپ (هدر بالا آبی + محتوای سفید)
        main_content_area = QWidget()
        main_content_area.setStyleSheet("background-color: #F8FAFC;")
        v_main = QVBoxLayout(main_content_area)
        v_main.setContentsMargins(0, 0, 0, 0)
        v_main.setSpacing(0)

        top_header = self._build_top_header()
        v_main.addWidget(top_header)

        self._stack = QStackedWidget()
        self._stack.setStyleSheet("background-color: #F8FAFC;")
        v_main.addWidget(self._stack, 1)

        # ثبت صفحه ۱: داشبورد اصلی
        self._dashboard_page = MainDashboardView()
        self._stack.addWidget(self._dashboard_page)

        # ثبت صفحه ۲: فرم استعلام و ثبت پرونده
        self._inquiry_vm = InquiryFormViewModel(self.inquiry_service)
        self._inquiry_page = InquiryCreateView(self._inquiry_vm)
        self._stack.addWidget(self._inquiry_page)

        self._generic_placeholders: Dict[str, QWidget] = {}

        root.addWidget(main_content_area, 1)

        # باز شدن پیش‌فرض روی داشبورد اصلی
        self.navigate("dashboard")

    def _build_top_header(self) -> QFrame:
        header = QFrame()
        header.setFixedHeight(54)
        header.setStyleSheet("""
            QFrame {
                background-color: #0A2540;
                border-bottom: 1px solid #14355A;
            }
        """)
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(16, 0, 16, 0)
        h_lay.setSpacing(12)

        # کاربر و پروفایل
        lbl_avatar = QLabel("👤")
        lbl_avatar.setStyleSheet("font-size: 18px; color: #FFFFFF; border: none;")
        h_lay.addWidget(lbl_avatar)

        lbl_user = QLabel("مدیر سیستم ▼")
        lbl_user.setStyleSheet("font-weight: bold; color: #FFFFFF; font-size: 12px; border: none;")
        h_lay.addWidget(lbl_user)

        lbl_lang = QLabel("🌐")
        lbl_lang.setStyleSheet("color: #FFFFFF; border: none; font-size: 14px;")
        lbl_mail = QLabel("✉️")
        lbl_mail.setStyleSheet("color: #FFFFFF; border: none; font-size: 14px;")
        
        lbl_bell = QLabel("🔔 5")
        lbl_bell.setStyleSheet("background-color: #EF4444; color: white; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: bold; border: none;")
        
        h_lay.addWidget(lbl_lang)
        h_lay.addWidget(lbl_mail)
        h_lay.addWidget(lbl_bell)

        h_lay.addStretch(1)

        # باکس جستجو
        search_box = QLineEdit()
        search_box.setPlaceholderText("جستجو در سیستم...")
        search_box.setFixedWidth(280)
        search_box.setStyleSheet("""
            QLineEdit {
                background-color: #133357;
                border: 1px solid #234B78;
                border-radius: 6px;
                padding: 4px 10px;
                color: #FFFFFF;
                font-size: 11px;
            }
        """)
        h_lay.addWidget(search_box)

        btn_menu = QPushButton("☰")
        btn_menu.setFixedWidth(32)
        btn_menu.setStyleSheet("background: transparent; border: none; font-size: 16px; color: #FFFFFF;")
        h_lay.addWidget(btn_menu)

        return header

    def _build_sidebar(self) -> QWidget:
        container = QWidget()
        container.setFixedWidth(240)
        container.setStyleSheet("background-color: #0A2540; border-left: 1px solid #14355A;")
        
        c_lay = QVBoxLayout(container)
        c_lay.setContentsMargins(0, 0, 0, 0)
        c_lay.setSpacing(0)

        # لوگوی بالا
        logo_frame = QFrame()
        logo_frame.setFixedHeight(68)
        logo_frame.setStyleSheet("background-color: #081D33; border-bottom: 1px solid #14355A;")
        logo_lay = QVBoxLayout(logo_frame)
        logo_lay.setContentsMargins(14, 8, 14, 8)
        
        logo_title = QLabel("🚢 D.D.Vala")
        logo_title.setStyleSheet("font-size: 17px; font-weight: bold; color: #FFFFFF; border: none;")
        logo_sub = QLabel("حمل و نقل بین‌المللی")
        logo_sub.setStyleSheet("font-size: 10px; color: #94A3B8; border: none;")
        logo_lay.addWidget(logo_title)
        logo_lay.addWidget(logo_sub)
        c_lay.addWidget(logo_frame)

        # منوی ناوبری
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background-color: transparent;")

        menu_widget = QWidget()
        lay = QVBoxLayout(menu_widget)
        lay.setContentsMargins(8, 10, 8, 10)
        lay.setSpacing(3)

        items = [
            ("dashboard", "داشبورد اصلی", "🏠"),
            ("shipments", "مدیریت پرونده‌ها (استعلام)", "📁"),
            ("crm", "مدیریت ارتباط با مشتریان (CRM)", "👥"),
            ("partners", "مدیریت همکاران و نمایندگان", "🤝"),
            ("customs", "مدیریت امور گمرکی و ترخیص", "🏛️"),
            ("transit", "مدیریت ترانزیت و کریری", "🚛"),
            ("shipping", "مدیریت خطوط کشتیرانی", "🚢"),
            ("warehouse", "مدیریت انبارداری و کالا", "📦"),
            ("finance", "مدیریت مالی و حسابداری", "💰"),
            ("treasury", "مدیریت خزانه‌داری و صرافی", "🏦"),
            ("tariffs", "مدیریت تعرفه‌ها و استعلام نرخ", "🏷️"),
            ("contracts", "مدیریت قراردادها و اسناد", "📑"),
            ("tasks", "مدیریت وظایف و فرآیندها", "✅"),
            ("reports", "گزارش‌گیری و هوش تجاری", "📊"),
            ("risk", "مدیریت ریسک و بیمه", "🛡️"),
            ("compliance", "انطباق و استانداردهای قانونی", "⚖️"),
            ("fleet", "مدیریت ناوگان و تجهیزات", "🚚"),
            ("fuel", "مدیریت سوخت و تردد", "⛽"),
            ("personnel", "منابع انسانی و دستمزد", "👤"),
            ("settings", "تنظیمات پایه و سیستم", "⚙️"),
            ("integrations", "ارتباطات خارجی و وب‌سرویس", "🔗"),
            ("backup", "مدیریت پشتیبان‌گیری و امنیت", "💾"),
        ]

        for route, caption, icon in items:
            btn = QPushButton(f"{icon}  {caption}")
            btn.setCheckable(True)
            btn.setStyleSheet("""
                QPushButton {{
                    text-align: right;
                    padding: 8px 12px;
                    border: none;
                    border-radius: 6px;
                    color: #E2E8F0;
                    font-size: 11px;
                }}
                QPushButton:hover {{
                    background-color: #133961;
                    color: #FFFFFF;
                }}
                QPushButton:checked {{
                    background-color: #0066CC;
                    color: #FFFFFF;
                    font-weight: bold;
                }}
            """)
            btn.clicked.connect(lambda checked=False, r=route: self.navigate(r))
            lay.addWidget(btn)
            self._nav_buttons[route] = btn

        lay.addStretch(1)
        scroll.setWidget(menu_widget)
        c_lay.addWidget(scroll)

        return container

    def _get_or_create_placeholder(self, title: str) -> QWidget:
        if title not in self._generic_placeholders:
            panel = QFrame()
            panel.setStyleSheet("background-color: #FFFFFF; margin: 15px; border-radius: 8px; border: 1px solid #E2E8F0; padding: 20px;")
            lay = QVBoxLayout(panel)
            lbl = QLabel(f"ماژول «{title}» در دست پیاده‌سازی و اتصال داده‌های دیتابیس است.")
            lbl.setStyleSheet("color: #475569; font-size: 14px; font-weight: bold;")
            lay.addWidget(lbl)
            lay.addStretch(1)
            self._stack.addWidget(panel)
            self._generic_placeholders[title] = panel
        return self._generic_placeholders[title]

    def navigate(self, route: str) -> None:
        for r, b in self._nav_buttons.items():
            b.setChecked(r == route)

        if route == "dashboard":
            self._stack.setCurrentWidget(self._dashboard_page)
        elif route == "shipments":
            self._stack.setCurrentWidget(self._inquiry_page)
        else:
            caption = self._nav_buttons[route].text() if route in self._nav_buttons else route
            page = self._get_or_create_placeholder(caption)
            self._stack.setCurrentWidget(page)
