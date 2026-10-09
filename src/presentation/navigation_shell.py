# -*- coding: utf-8 -*-
"""
DDV_ERP - Canonical Navigation Shell & Modular Dynamic Router
Location: src/presentation/navigation_shell.py
Full Production Implementation. Connects Sidebar DG01-DG21 directly to module views.
"""

from __future__ import annotations

import importlib
import logging
from typing import TYPE_CHECKING, Any, Dict, Optional

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.presentation.widgets.placeholder_page import PlaceholderPage

if TYPE_CHECKING:
    from src.infrastructure.database.lifecycle import DatabaseManager

logger = logging.getLogger("DDV_ERP.Presentation.NavigationShell")

# رجیستری متمرکز نگاشت سایدبار به کلاس‌ها و پکیج‌های ماژولار
MODULE_REGISTRY: Dict[str, Dict[str, str]] = {
    "DG01": {
        "title": "مدیریت پرونده‌ها و استعلام حمل",
        "module": "src.modules.dg01_shipment_management.main_view",
        "class": "ShippingInquiryView",
    },
    "DG02": {
        "title": "مدیریت ارتباط با مشتریان (CRM)",
        "module": "src.modules.dg02_customer_management.main_view",
        "class": "CustomerView",
    },
    "DG03": {
        "title": "مدیریت شرکا و نمایندگان",
        "module": "src.modules.dg03_partner_management.main_view",
        "class": "PartnerManagementView",
    },
    "DG04": {
        "title": "مدیریت کالا و انبارداری",
        "module": "src.modules.dg04_cargo_management.main_view",
        "class": "GoodsView",
    },
    "DG05": {
        "title": "مدیریت ناوگان حمل‌ونقل",
        "module": "src.modules.dg05_fleet_management.main_view",
        "class": "FleetView",
    },
    "DG06": {
        "title": "مدیریت رانندگان",
        "module": "src.modules.dg06_driver_management.main_view",
        "class": "DriverView",
    },
    "DG07": {
        "title": "مدیریت گمرک و ترخیص",
        "module": "src.modules.dg07_customs_management.main_view",
        "class": "CustomsView",
    },
    "DG08": {
        "title": "مدیریت اسناد و مدارک",
        "module": "src.modules.dg08_document_management.main_view",
        "class": "DocsView",
    },
    "DG09": {
        "title": "مدیریت مالی و حسابداری",
        "module": "src.modules.dg09_accounting.main_view",
        "class": "FinanceAccountingView",
    },
    "DG10": {
        "title": "مدیریت خزانه‌داری و صرافی",
        "module": "src.modules.dg10_treasury.main_view",
        "class": "TreasuryView",
    },
    "DG11": {
        "title": "مدیریت فروش و بازاریابی",
        "module": "src.modules.dg11_sales.main_view",
        "class": "SalesView",
    },
    "DG12": {
        "title": "مدیریت انبارداری مرکزی",
        "module": "src.modules.dg12_warehouse.main_view",
        "class": "WarehouseView",
    },
    "DG13": {
        "title": "مدیریت منابع انسانی و دستمزد",
        "module": "src.modules.dg13_hr.main_view",
        "class": "HrView",
    },
    "DG14": {
        "title": "مدیریت حقوقی و قراردادها",
        "module": "src.modules.dg14_legal.main_view",
        "class": "LegalView",
    },
    "DG15": {
        "title": "مدیریت تدارکات و خرید",
        "module": "src.modules.dg15_procurement.main_view",
        "class": "ProcurementView",
    },
    "DG16": {
        "title": "هوش تجاری و گزارشات تحلیلی",
        "module": "src.modules.dg16_business_intelligence.main_view",
        "class": "BiView",
    },
    "DG17": {
        "title": "مدیریت فرآیندها و گردش کار (BPM)",
        "module": "src.modules.dg17_workflow.main_view",
        "class": "WorkflowView",
    },
    "DG18": {
        "title": "تنظیمات پایه و پیکربندی سامانه",
        "module": "src.modules.dg18_system_configuration.main_view",
        "class": "SystemSettingsView",
    },
    "DG19": {
        "title": "مدیریت دسترسی و امنیت سیستم",
        "module": "src.modules.dg19_security.main_view",
        "class": "AccessManagementView",
    },
    "DG20": {
        "title": "ارتباطات و وب‌سرویس‌های خارجی",
        "module": "src.modules.dg20_integrations.main_view",
        "class": "IntegrationsView",
    },
    "DG21": {
        "title": "داشبورد مدیریتی کلان",
        "module": "src.modules.dg21_executive_dashboard.main_view",
        "class": "MainDashboardView",
    },
}


class DashboardShell(QWidget):
    """
    پوسته اصلی سیستم D.D.Vala ERP شامل نوار ابزار بالا، سایدبار راست‌چین استاندارد و رجیستری ماژول‌ها
    """

    def __init__(self, db_manager: DatabaseManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self._nav_buttons: Dict[str, QPushButton] = {}
        self._views_cache: Dict[str, QWidget] = {}

        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._setup_ui()
        self.navigate("dashboard")

    def _setup_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # نوار بالایی سیستم (Header)
        self.header = self._build_top_header()
        root_layout.addWidget(self.header)

        # بدنه اصلی (سایدبار سمت راست + محیط کاربری سمت چپ)
        body = QWidget()
        body.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self._stack = QStackedWidget()
        self._stack.setStyleSheet("background-color: #F8FAFC;")
        self._stack.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        sidebar = self._build_sidebar()

        # چیدمان بر اساس جهت راست به چپ: سایدبار در راست، محتوا در چپ
        body_layout.addWidget(sidebar)
        body_layout.addWidget(self._stack, stretch=1)

        root_layout.addWidget(body, stretch=1)

    def _build_top_header(self) -> QWidget:
        header = QFrame()
        header.setFixedHeight(64)
        header.setStyleSheet(
            """
            QFrame {
                background-color: #FFFFFF;
                border-bottom: 1px solid #E2E8F0;
            }
        """
        )

        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(12)

        # بخش راست: عنوان نرم‌افزار و دکمه منو
        right_box = QHBoxLayout()
        right_box.setSpacing(12)

        toggle_btn = QPushButton("☰")
        toggle_btn.setFixedSize(36, 36)
        toggle_btn.setCursor(Qt.PointingHandCursor)
        toggle_btn.setStyleSheet(
            """
            QPushButton {
                background: transparent;
                border: 1px solid #E2E8F0;
                border-radius: 6px;
                font-size: 16px;
                color: #475569;
            }
            QPushButton:hover {
                background: #F1F5F9;
            }
        """
        )

        title_lbl = QLabel("سامانه مدیریت سازمانی و لجستیک بین‌الملل | D.D.Vala ERP")
        title_lbl.setFont(QFont("Segoe UI", 11, QFont.Bold))
        title_lbl.setStyleSheet("color: #0F172A; border: none;")

        right_box.addWidget(toggle_btn)
        right_box.addWidget(title_lbl)

        # بخش چپ: وضعیت کاربر و آنلاین بودن
        left_box = QHBoxLayout()
        left_box.setSpacing(16)

        user_lbl = QLabel("مدیر سیستم (ادمین ارشد)")
        user_lbl.setFont(QFont("Segoe UI", 10))
        user_lbl.setStyleSheet("color: #334155; border: none;")

        status_badge = QLabel("● آنلاین")
        status_badge.setFont(QFont("Segoe UI", 9, QFont.Bold))
        status_badge.setStyleSheet("color: #10B981; border: none;")

        left_box.addWidget(status_badge)
        left_box.addWidget(user_lbl)

        layout.addLayout(right_box)
        layout.addStretch()
        layout.addLayout(left_box)

        return header

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setFixedWidth(270)
        sidebar.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        sidebar.setStyleSheet(
            """
            QFrame {
                background-color: #0B2238;
                border-left: 1px solid #1E3A5F;
            }
        """
        )

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # سربرگ و لوگوی سایدبار
        brand_frame = QFrame()
        brand_frame.setFixedHeight(75)
        brand_frame.setStyleSheet("background-color: #081B2D; border-bottom: 1px solid #1E3A5F;")
        brand_layout = QVBoxLayout(brand_frame)
        brand_layout.setAlignment(Qt.AlignCenter)

        brand_title = QLabel("D.D.Vala ERP")
        brand_title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        brand_title.setStyleSheet("color: #FFFFFF; border: none;")

        brand_sub = QLabel("حمل و نقل بین‌المللی")
        brand_sub.setFont(QFont("Segoe UI", 8))
        brand_sub.setStyleSheet("color: #94A3B8; border: none;")

        brand_layout.addWidget(brand_title, alignment=Qt.AlignCenter)
        brand_layout.addWidget(brand_sub, alignment=Qt.AlignCenter)
        layout.addWidget(brand_frame)

        # اسکرول لیست ماژول‌ها
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        scroll.setStyleSheet("background: transparent; border: none;")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        menu_container = QWidget()
        menu_container.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        menu_container.setStyleSheet("background: transparent;")
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setContentsMargins(8, 12, 8, 12)
        menu_layout.setSpacing(4)

        # ۱. دکمه داشبورد مدیریت
        btn_dash = self._create_nav_button("dashboard", "📊", "داشبورد مدیریت")
        menu_layout.addWidget(btn_dash)

        # ۲. ایجاد دکمه‌های مرتب‌شده DG01 تا DG21 با تراز راست‌به‌چپ
        for dg_code, info in MODULE_REGISTRY.items():
            btn = self._create_nav_button(dg_code, "📁", f"{dg_code} - {info['title']}")
            menu_layout.addWidget(btn)

        menu_layout.addStretch()
        scroll.setWidget(menu_container)
        layout.addWidget(scroll)

        return sidebar

    def _create_nav_button(self, route_key: str, icon_symbol: str, label_text: str) -> QPushButton:
        btn = QPushButton(f"  {icon_symbol}   {label_text}")
        btn.setFixedHeight(40)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFont(QFont("Segoe UI", 9))
        btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        btn.setStyleSheet(
            """
            QPushButton {
                color: #CBD5E1;
                background-color: transparent;
                border: none;
                border-radius: 6px;
                text-align: right;
                padding-right: 14px;
                padding-left: 8px;
            }
            QPushButton:hover {
                background-color: #1E3A5F;
                color: #FFFFFF;
            }
            QPushButton:checked {
                background-color: #0284C7;
                color: #FFFFFF;
                font-weight: bold;
            }
        """
        )
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.clicked.connect(lambda: self.navigate(route_key))
        self._nav_buttons[route_key] = btn
        return btn

    def navigate(self, route: str) -> None:
        """هدایت سیستم به ویجت مورد نظر همراه با مدیریت کش و بارگذاری ماژولار"""
        if route in self._nav_buttons:
            self._nav_buttons[route].setChecked(True)

        if route in self._views_cache:
            target_widget = self._views_cache[route]
            self._stack.setCurrentWidget(target_widget)
            return

        new_view: Optional[QWidget] = None

        if route == "dashboard":
            try:
                from src.modules.dg21_executive_dashboard.main_view import MainDashboardView
                new_view = MainDashboardView()
            except Exception as e:
                logger.error(f"Failed to load MainDashboardView: {e}")
                new_view = PlaceholderPage(
                    title="داشبورد مدیریتی",
                    description="خطا در فراخوانی داشبورد کلان.",
                )
        elif route in MODULE_REGISTRY:
            reg = MODULE_REGISTRY[route]
            mod_path = reg["module"]
            cls_name = reg["class"]
            title = reg["title"]

            try:
                mod = importlib.import_module(mod_path)
                view_cls = getattr(mod, cls_name)

                try:
                    new_view = view_cls(db_manager=self.db_manager)
                except TypeError:
                    new_view = view_cls()
            except Exception as ex:
                logger.warning(f"Could not load module {route} ({mod_path}): {ex}")
                new_view = PlaceholderPage(
                    title=f"ماژول «{title}»",
                    description=f"ماژول {route} در دست تکمیل منطق عملیاتی و پایگاه داده است.",
                )

        if new_view is not None:
            new_view.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            self._views_cache[route] = new_view
            self._stack.addWidget(new_view)
            self._stack.setCurrentWidget(new_view)
