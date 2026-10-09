from __future__ import annotations

import sys
import inspect
from typing import Optional, Dict, Any, Type
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QStackedWidget, QLabel, QPushButton, QFrame, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QFont, QCursor

# Safe imports for all Views
try:
    from src.presentation.views.dashboard_view import DashboardView
except ImportError:
    try:
        from src.presentation.views.main_dashboard_view import MainDashboardView as DashboardView
    except ImportError:
        DashboardView = None

try:
    from src.presentation.views.case_registration_view import CaseRegistrationView
except ImportError:
    CaseRegistrationView = None

try:
    from src.presentation.views.crm_view import CRMView
except ImportError:
    CRMView = None

try:
    from src.presentation.views.partners_view import PartnersView
except ImportError:
    PartnersView = None

try:
    from src.presentation.views.transport_view import TransportView
except ImportError:
    TransportView = None


class MainWindow(QMainWindow):
    """پنجره اصلی سامانه جامع D.D.Vala ERP"""
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.views_map: Dict[str, QWidget] = {}
        self.menu_buttons: Dict[str, QPushButton] = {}
        self.current_code = "DG00"

        self.setWindowTitle("D.D.Vala ERP - سامانه جامع حمل و نقل بین‌المللی")
        self.resize(1380, 850)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        root_layout = QHBoxLayout(main_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ۱. سایدبار راست
        sidebar = self.build_sidebar()
        root_layout.addWidget(sidebar)

        # ۲. پنل محتوا و سربرگ
        content_wrapper = QWidget()
        content_wrapper.setStyleSheet("background-color: #F8FAFC;")
        content_layout = QVBoxLayout(content_wrapper)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # سربرگ بالا
        top_header = self.build_header()
        content_layout.addWidget(top_header)

        # پشته نمایش ویوها
        self.stacked_widget = QStackedWidget()
        content_layout.addWidget(self.stacked_widget)

        root_layout.addWidget(content_wrapper, stretch=1)

        # بارگذاری و ثبت هوشمند ویوها
        self.setup_views()
        self.navigate_to("DG00")

    def build_header(self) -> QWidget:
        header = QFrame()
        header.setFixedHeight(64)
        header.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-bottom: 1px solid #E2E8F0;
            }
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(24, 0, 24, 0)

        title_lbl = QLabel("سامانه مدیریت لجستیک و زنجیره تأمین بین‌المللی D.D.Vala")
        title_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        
        user_info = QLabel("👤 کاربر ارشد سامانه | آنلاین")
        user_info.setStyleSheet("font-size: 12px; color: #0284C7; border: none; font-weight: 500;")

        h_layout.addWidget(title_lbl)
        h_layout.addStretch()
        h_layout.addWidget(user_info)
        return header

    def build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #0F172A;
                border: none;
            }
            QLabel {
                color: #FFFFFF;
                border: none;
            }
            QScrollBar:vertical {
                width: 4px;
                background: #0F172A;
            }
            QScrollBar::handle:vertical {
                background: #334155;
                border-radius: 2px;
            }
        """)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(0, 0, 0, 0)
        side_layout.setSpacing(0)

        # لوگو و برند
        brand_frame = QFrame()
        brand_frame.setFixedHeight(64)
        brand_frame.setStyleSheet("background-color: #0284C7;")
        b_layout = QVBoxLayout(brand_frame)
        b_layout.setContentsMargins(16, 0, 16, 0)
        b_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        brand_lbl = QLabel("🚢 D.D.Vala ERP")
        brand_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        b_layout.addWidget(brand_lbl)
        side_layout.addWidget(brand_frame)

        # اسکرول لیست ماژول‌ها
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background-color: transparent; border: none;")

        menu_container = QWidget()
        menu_container.setStyleSheet("background-color: transparent;")
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setContentsMargins(8, 12, 8, 12)
        menu_layout.setSpacing(4)

        modules = [
            ("DG00", "داشبورد مدیریت", "📊"),
            ("DG01", "مدیریت پرونده‌ها", "📁"),
            ("DG02", "مدیریت ارتباط با مشتریان (CRM)", "👥"),
            ("DG03", "مدیریت شرکا و نمایندگان", "🤝"),
            ("DG04", "مدیریت حمل و نقل", "🚚"),
            ("DG05", "مدیریت کالا", "📦"),
            ("DG06", "مدیریت ناوگان", "🚛"),
            ("DG07", "مدیریت رانندگان", "👤"),
            ("DG08", "مدیریت گمرک و ترخیص", "🏛️"),
            ("DG09", "مدیریت اسناد", "📄"),
            ("DG10", "مدیریت مالی و حسابداری", "💳"),
            ("DG11", "مدیریت خزانه‌داری", "🏦"),
            ("DG12", "مدیریت بانک و ارز", "💱"),
            ("DG13", "مدیریت رهگیری (Tracking)", "📍"),
            ("DG14", "مدیریت اعلان‌ها و وظایف", "🔔"),
            ("DG15", "مدیریت گزارشات و BI", "📈"),
            ("DG16", "مدیریت جستجوگرها", "🔍"),
            ("DG17", "مدیریت دسترسی‌ها", "🔐"),
            ("DG18", "تنظیمات سیستم", "⚙️"),
            ("DG19", "مدیریت ارتباطات خارجی", "🌐"),
            ("DG20", "مدیریت پشتیبان‌گیری", "💾"),
            ("DG21", "داشبورد مدیریتی", "🖥️")
        ]

        for code, title, icon in modules:
            btn = QPushButton(f"  {icon}  {title}")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setFixedHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #94A3B8;
                    font-size: 12px;
                    text-align: right;
                    padding-right: 12px;
                    border: none;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    background-color: #1E293B;
                    color: #F8FAFC;
                }
            """)
            btn.clicked.connect(lambda checked=False, c=code: self.navigate_to(c))
            self.menu_buttons[code] = btn
            menu_layout.addWidget(btn)

        menu_layout.addStretch()
        scroll.setWidget(menu_container)
        side_layout.addWidget(scroll)

        return sidebar

    def _instantiate_view(self, view_cls: Type[QWidget]) -> Optional[QWidget]:
        """نمونه‌سازی ایمن و منعطف برای انواع فرمت‌های سازنده در ویوها"""
        if not view_cls:
            return None
        try:
            sig = inspect.signature(view_cls.__init__)
            params = sig.parameters

            # سناریو ۱: کلاس هر دو پارامتر db_manager و parent را می‌پذیرد
            if "db_manager" in params:
                return view_cls(db_manager=self.db_manager)
            # سناریو ۲: کلاس پارامتری ندارد جز self
            elif len(params) <= 1:
                return view_cls()
            # سناریو ۳: کلاس فقط parent (که باید QWidget باشد) می‌پذیرد
            else:
                return view_cls(parent=None)
        except Exception:
            try:
                return view_cls()
            except Exception:
                return None

    def setup_views(self):
        views_config = [
            ("DG00", DashboardView, "داشبورد اصلی"),
            ("DG01", CaseRegistrationView, "مدیریت پرونده‌ها"),
            ("DG02", CRMView, "مدیریت ارتباط با مشتریان (CRM)"),
            ("DG03", PartnersView, "مدیریت شرکا و نمایندگان"),
            ("DG04", TransportView, "مدیریت حمل و نقل"),
        ]

        for code, cls_ref, fallback_title in views_config:
            instance = self._instantiate_view(cls_ref)
            if instance:
                self.views_map[code] = instance
            else:
                self.views_map[code] = self._create_placeholder(fallback_title)
            self.stacked_widget.addWidget(self.views_map[code])

    def _create_placeholder(self, title: str) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        lbl = QLabel(f"صفحه {title} در حال بارگذاری یا توسعه است.")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("font-size: 16px; color: #64748B;")
        l.addWidget(lbl)
        return w

    def navigate_to(self, code: str):
        if code in self.views_map:
            self.stacked_widget.setCurrentWidget(self.views_map[code])
        else:
            temp_w = self._create_placeholder(code)
            self.stacked_widget.addWidget(temp_w)
            self.views_map[code] = temp_w
            self.stacked_widget.setCurrentWidget(temp_w)

        # برجسته‌سازی تب فعال
        for c, btn in self.menu_buttons.items():
            if c == code:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #0284C7;
                        color: #FFFFFF;
                        font-weight: bold;
                        font-size: 12px;
                        text-align: right;
                        padding-right: 12px;
                        border-radius: 6px;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: transparent;
                        color: #94A3B8;
                        font-size: 12px;
                        text-align: right;
                        padding-right: 12px;
                        border: none;
                        border-radius: 6px;
                    }
                    QPushButton:hover {
                        background-color: #1E293B;
                        color: #F8FAFC;
                    }
                """)