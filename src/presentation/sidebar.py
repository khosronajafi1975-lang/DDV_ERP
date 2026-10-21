# src/presentation/sidebar.py
"""
Sidebar Module - D.D.Vala ERP
Compliant with 'دستورالعمل نهایی.txt'
Independent, decoupled navigation sidebar for DG01 through DG21.
Enforces Right-to-Left layout and pure white typography.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QWidget,
)


@dataclass(frozen=True)
class ModuleSpec:
    code: str
    title: str
    icon: str
    route: str
    description: str
    order: int
    badge: Optional[str] = None
    enabled: bool = True


# سرفصل‌های ۲۱ ماژول استاندارد طبق ساختار مصوب سیستم
DEFAULT_MODULES_SPECS: List[ModuleSpec] = [
    ModuleSpec("DG-01", "مدیریت پرونده‌ها", "📁", "dg01_shipment", "مدیریت و کارتابل پرونده‌های حمل", 1),
    ModuleSpec("DG-02", "مدیریت ارتباط با مشتریان (CRM)", "👥", "dg02_crm", "مدیریت سرنخ‌ها، مشتریان و تعاملات", 2),
    ModuleSpec("DG-03", "مدیریت شرکا و نمایندگان", "🤝", "dg03_partners", "شبکه نمایندگان داخلی و بین‌المللی", 3),
    ModuleSpec("DG-04", "مدیریت حمل‌ونقل", "🚚", "dg04_transport", "عملیات جاده‌ای، دریایی، ریلی و هوایی", 4),
    ModuleSpec("DG-05", "مدیریت کالا", "📦", "dg05_cargo", "فهرست اقلام، بسته‌بندی، HS Code و ارزش‌گذاری", 5),
    ModuleSpec("DG-06", "مدیریت ناوگان", "🚛", "dg06_fleet", "مدیریت کشنده‌ها، تریلرها و اسناد فنی", 6),
    ModuleSpec("DG-07", "مدیریت رانندگان", "👤", "dg07_drivers", "اطلاعات هویتی، مدارک و سوابق رانندگان", 7),
    ModuleSpec("DG-08", "مدیریت گمرک و ترخیص", "🛃", "dg08_customs", "اظهارنامه‌ها، کوتاژ و تشریفات ترخیص", 8),
    ModuleSpec("DG-09", "مدیریت اسناد", "📄", "dg09_documents", "بارنامه، مانیفست، راهنامه و اسناد تجاری", 9),
    ModuleSpec("DG-10", "مدیریت مالی و حسابداری", "💰", "dg10_accounting", "اسناد دوبل، دفتر کل، تراز و حساب‌ها", 10),
    ModuleSpec("DG-11", "مدیریت خزانه‌داری", "🏛️", "dg11_treasury", "خزانه‌داری، چک‌ها، انتقالات بانکی و ارزی", 11),
    ModuleSpec("DG-12", "مدیریت بانک و ارز", "💱", "dg12_banking", "جدول کرایه‌ها، نرخ‌های ارزی و تسعیر", 12),
    ModuleSpec("DG-13", "مدیریت رهگیری (Tracking)", "📍", "dg13_tracking", "رهگیری لحظه‌ای، گزارش موقعیت و وقایع", 13),
    ModuleSpec("DG-14", "مدیریت اعلان‌ها و وظایف", "🔔", "dg14_notifications", "کارتابل وظایف و هشدارها", 14, badge="12"),
    ModuleSpec("DG-15", "مدیریت گزارشات و BI", "📈", "dg15_bi", "داشبوردهای مدیریتی، سودآوری و KPIها", 15),
    ModuleSpec("DG-16", "مدیریت انبارداری", "🏬", "dg16_warehouse", "مدیریت موجودی، رسید و حواله انبار", 16),
    ModuleSpec("DG-17", "مدیریت منابع انسانی (HR)", "👔", "dg17_hr", "پرسنل، قراردادها، احکام و حقوق", 17),
    ModuleSpec("DG-18", "مدیریت حقوقی و قراردادها", "⚖️", "dg18_legal", "قراردادهای کارفرما، نمایندگی و دعاوی", 18),
    ModuleSpec("DG-19", "مدیریت تنظیمات سیستم", "⚙️", "dg19_settings", "پیکربندی پایگاه، سرورها و الگوها", 19),
    ModuleSpec("DG-20", "مدیریت ارتباطات خارجی", "🔗", "dg20_integrations", "اتصال به وب‌سرویس‌ها و سامانه‌ها", 20),
    ModuleSpec("DG-21", "مدیریت پشتیبان‌گیری", "💾", "dg21_backup", "بکاپ‌گیری دوره‌ای و بازیابی داده‌ها", 21),
]


class SidebarButton(QPushButton):
    """دکمه بهینه‌شده ناوبری سایدبار با فونت و کاراکترهای سفید در تمام حالات"""
    def __init__(self, spec: ModuleSpec, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.spec = spec
        self.setFixedHeight(44)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        self.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #1E3A8A;
            }
            QPushButton:checked {
                background-color: #1D4ED8;
            }
        """)

        btn_layout = QHBoxLayout(self)
        btn_layout.setContentsMargins(12, 0, 12, 0)
        btn_layout.setSpacing(8)

        # آیکون سمت راست (ابتدای خط در RTL)
        self.icon_lbl = QLabel(spec.icon)
        self.icon_lbl.setStyleSheet("font-size: 14px; background: transparent; border: none;")
        btn_layout.addWidget(self.icon_lbl)

        # عنوان ماژول
        self.text_lbl = QLabel(spec.title)
        self.text_lbl.setStyleSheet("color: #FFFFFF; font-family: 'IRANSans', 'Segoe UI'; font-size: 11px; font-weight: 500; background: transparent; border: none;")
        btn_layout.addWidget(self.text_lbl)

        btn_layout.addStretch()

        # نشانگر اعلان (در صورت وجود)
        if spec.badge:
            badge_lbl = QLabel(spec.badge)
            badge_lbl.setStyleSheet("""
                background-color: #EF4444;
                color: #FFFFFF;
                border-radius: 8px;
                font-size: 9px;
                font-weight: bold;
                padding: 1px 6px;
                border: none;
            """)
            btn_layout.addWidget(badge_lbl)

        # فلش راهنما در انتهای دکمه
        self.arrow_lbl = QLabel("‹")
        self.arrow_lbl.setStyleSheet("color: #FFFFFF; font-size: 14px; background: transparent; border: none;")
        btn_layout.addWidget(self.arrow_lbl)


class RightSidebar(QFrame):
    """کامپوننت سایدبار مستقل سمت راست با استانداردسازی کامل RTL و رنگ سفید"""
    module_requested = Signal(str)
    dashboard_requested = Signal()

    def __init__(self, modules: Optional[List[ModuleSpec]] = None, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.modules = modules or DEFAULT_MODULES_SPECS
        self.btn_map: Dict[str, SidebarButton] = {}
        
        self.setFixedWidth(270)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet("""
            RightSidebar {
                background-color: #0B2046;
                border: none;
            }
        """)
        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # هدر برند سازمانی
        brand_frame = QFrame()
        brand_frame.setFixedHeight(95)
        brand_frame.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        brand_layout = QVBoxLayout(brand_frame)
        brand_layout.setContentsMargins(16, 16, 16, 8)
        brand_layout.setSpacing(4)

        brand_logo = QLabel("🌐 D.D.Vala")
        brand_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_logo.setStyleSheet("color: #FFFFFF; font-family: 'IRANSans', 'Segoe UI'; font-size: 16px; font-weight: bold;")

        brand_subtitle = QLabel("حمل‌ونقل بین‌المللی اهلی")
        brand_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_subtitle.setStyleSheet("color: #FFFFFF; font-family: 'IRANSans', 'Segoe UI'; font-size: 10px;")

        brand_layout.addWidget(brand_logo)
        brand_layout.addWidget(brand_subtitle)
        main_layout.addWidget(brand_frame)

        # دکمه داشبورد اصلی
        dash_container = QWidget()
        dash_container.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dash_layout = QVBoxLayout(dash_container)
        dash_layout.setContentsMargins(8, 0, 8, 6)

        self.btn_dashboard = QPushButton()
        self.btn_dashboard.setFixedHeight(44)
        self.btn_dashboard.setCheckable(True)
        self.btn_dashboard.setChecked(True)
        self.btn_dashboard.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_dashboard.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.btn_dashboard.setStyleSheet("""
            QPushButton {
                background-color: #1D4ED8;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #1E3A8A;
            }
        """)

        b_layout = QHBoxLayout(self.btn_dashboard)
        b_layout.setContentsMargins(12, 0, 12, 0)
        b_layout.setSpacing(8)

        d_icon = QLabel("🏠")
        d_icon.setStyleSheet("font-size: 14px; background: transparent; border: none;")
        b_layout.addWidget(d_icon)

        d_text = QLabel("داشبورد اصلی")
        d_text.setStyleSheet("color: #FFFFFF; font-family: 'IRANSans', 'Segoe UI'; font-size: 12px; font-weight: bold; background: transparent; border: none;")
        b_layout.addWidget(d_text)

        b_layout.addStretch()

        d_arrow = QLabel("‹")
        d_arrow.setStyleSheet("color: #FFFFFF; font-size: 14px; background: transparent; border: none;")
        b_layout.addWidget(d_arrow)

        self.btn_dashboard.clicked.connect(self._on_dashboard_clicked)
        dash_layout.addWidget(self.btn_dashboard)
        main_layout.addWidget(dash_container)

        # اسکرول لیست ماژول‌ها
        scroll = QScrollArea()
        scroll.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: #0B2046;
                width: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #1E3A8A;
                min-height: 20px;
                border-radius: 3px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        content = QWidget()
        content.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        content.setStyleSheet("background-color: transparent;")
        items_layout = QVBoxLayout(content)
        items_layout.setContentsMargins(8, 4, 8, 12)
        items_layout.setSpacing(3)

        for spec in sorted(self.modules, key=lambda m: m.order):
            btn = SidebarButton(spec)
            btn.setEnabled(spec.enabled)
            btn.clicked.connect(lambda checked=False, s=spec: self._on_module_clicked(s.route))
            items_layout.addWidget(btn)
            self.btn_map[spec.route] = btn

        items_layout.addStretch()
        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def _on_module_clicked(self, route: str) -> None:
        self.set_active_route(route)
        self.module_requested.emit(route)

    def _on_dashboard_clicked(self) -> None:
        self.set_active_route("dashboard")
        self.dashboard_requested.emit()

    def set_active_route(self, route: str) -> None:
        is_dash = route == "dashboard"
        self.btn_dashboard.setChecked(is_dash)
        self.btn_dashboard.setStyleSheet(
            "background-color: #1D4ED8; border: none; border-radius: 8px;"
            if is_dash else
            "background-color: transparent; border: none; border-radius: 8px;"
        )
        for r, btn in self.btn_map.items():
            checked = (r == route)
            btn.setChecked(checked)
