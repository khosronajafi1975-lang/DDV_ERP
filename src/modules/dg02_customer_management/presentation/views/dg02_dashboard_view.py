# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG02: Customer Relationship Management (CRM) Dashboard View
Fully matched to design layout (مدیریت ارتباط با مشتریان DG-02.webp)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont


class SubmoduleCard(QFrame):
    """کارت مربوط به زیرمجموعه‌های ماژول CRM"""
    def __init__(self, code: str, title: str, description: str, icon_symbol: str = "📄", parent=None):
        super().__init__(parent)
        self.setObjectName("submoduleCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(115)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 15))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)

        code_badge = QLabel(code)
        code_badge.setFixedSize(32, 24)
        code_badge.setAlignment(Qt.AlignCenter)
        code_badge.setStyleSheet("""
            background-color: #2563EB;
            color: #FFFFFF;
            font-size: 11px;
            font-weight: bold;
            border-radius: 6px;
        """)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        text_layout.setAlignment(Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #0F172A;")

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("font-size: 11px; color: #64748B; line-height: 1.4;")

        text_layout.addWidget(lbl_title)
        text_layout.addWidget(lbl_desc)

        icon_label = QLabel(icon_symbol)
        icon_label.setFixedSize(40, 40)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("""
            font-size: 18px;
            color: #2563EB;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            background-color: #F8FAFC;
        """)

        layout.addWidget(code_badge)
        layout.addLayout(text_layout, stretch=1)
        layout.addWidget(icon_label)

        self.setStyleSheet("""
            #submoduleCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #submoduleCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class StatKPICard(QFrame):
    """کارت آمار کلیدی بالای صفحه (KPI)"""
    def __init__(self, title: str, value: str, growth: str, icon_symbol: str, bg_color: str, fg_color: str, parent=None):
        super().__init__(parent)
        self.setObjectName("kpiCard")
        self.setFixedHeight(105)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(0, 0, 0, 12))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        icon_badge = QLabel(icon_symbol)
        icon_badge.setFixedSize(48, 48)
        icon_badge.setAlignment(Qt.AlignCenter)
        icon_badge.setStyleSheet(f"""
            background-color: {bg_color};
            color: {fg_color};
            font-size: 20px;
            border-radius: 24px;
        """)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(3)
        info_layout.setAlignment(Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 12px; color: #64748B;")

        lbl_value = QLabel(value)
        lbl_value.setStyleSheet("font-size: 22px; font-weight: bold; color: #0F172A;")

        lbl_growth = QLabel(f"↑ {growth} نسبت به ماه قبل")
        lbl_growth.setStyleSheet("font-size: 11px; font-weight: bold; color: #10B981;")

        info_layout.addWidget(lbl_title)
        info_layout.addWidget(lbl_value)
        info_layout.addWidget(lbl_growth)

        layout.addWidget(icon_badge)
        layout.addLayout(info_layout)

        self.setStyleSheet("""
            #kpiCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)


class DG02CustomerManagementView(QWidget):
    """داشبورد اصلی ماژول DG-02 مدیریت ارتباط با مشتریان (CRM)"""
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.setLayoutDirection(Qt.RightToLeft)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: #F8FAFC;")

        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(28, 20, 28, 28)
        layout.setSpacing(22)

        # هدر بالای صفحه
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(24)

        title_box = QVBoxLayout()
        title_box.setSpacing(8)

        lbl_header_title = QLabel("DG02 - مدیریت ارتباط با مشتریان (CRM)")
        lbl_header_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        lbl_breadcrumb = QLabel("🏠 داشبورد  /  مدیریت ارتباط با مشتریان (CRM)")
        lbl_breadcrumb.setStyleSheet("font-size: 12px; color: #64748B;")

        lbl_description = QLabel(
            "این بخش شامل مدیریت جامع اطلاعات مشتریان، پیگیری ارتباطات، فرصت‌های فروش، "
            "قراردادها، رضایت مشتری و تحلیل عملکرد مشتریان می‌باشد."
        )
        lbl_description.setStyleSheet("font-size: 13px; color: #475569; margin-top: 6px;")
        lbl_description.setWordWrap(True)

        title_box.addWidget(lbl_header_title)
        title_box.addWidget(lbl_breadcrumb)
        title_box.addWidget(lbl_description)

        banner_box = QFrame()
        banner_box.setFixedSize(220, 110)
        banner_box.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3B82F6, stop:1 #1D4ED8);
            border-radius: 14px;
        """)
        banner_layout = QVBoxLayout(banner_box)
        banner_lbl = QLabel("📊 CRM System")
        banner_lbl.setAlignment(Qt.AlignCenter)
        banner_lbl.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold;")
        banner_layout.addWidget(banner_lbl)

        header_layout.addLayout(title_box, stretch=1)
        header_layout.addWidget(banner_box)
        layout.addWidget(header_container)

        # کارت‌های KPI
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(14)

        kpi_layout.addWidget(StatKPICard("رضایت مشتری", "4.6 / 5", "7%", "✔", "#FEE2E2", "#EF4444"))
        kpi_layout.addWidget(StatKPICard("قراردادهای فعال", "128", "9%", "🤝", "#FEF3C7", "#D97706"))
        kpi_layout.addWidget(StatKPICard("ارتباطات این ماه", "240", "15%", "🎧", "#DCFCE7", "#16A34A"))
        kpi_layout.addWidget(StatKPICard("مشتریان جدید", "86", "8%", "👤+", "#E0F2FE", "#0284C7"))
        kpi_layout.addWidget(StatKPICard("کل مشتریان", "1,248", "12%", "👥", "#F3E8FF", "#9333EA"))

        layout.addLayout(kpi_layout)

        # عنوان زیرمجموعه‌ها
        section_box = QVBoxLayout()
        section_box.setSpacing(6)
        
        lbl_sub_title = QLabel("زیر مجموعه‌ها")
        lbl_sub_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0F172A;")
        
        tab_indicator = QFrame()
        tab_indicator.setFixedSize(48, 3)
        tab_indicator.setStyleSheet("background-color: #2563EB; border-radius: 1px;")

        section_box.addWidget(lbl_sub_title)
        section_box.addWidget(tab_indicator)
        layout.addLayout(section_box)

        # گرید زیرمجموعه‌ها
        grid_layout = QGridLayout()
        grid_layout.setSpacing(14)

        submodules = [
            (0, 0, "04", "قراردادها", "ثبت و مدیریت قراردادها و توافقات با مشتریان", "📋"),
            (0, 1, "03", "فرصت‌های فروش", "مدیریت فرصت‌های فروش از مرحله ایجاد تا تبدیل به قرارداد", "🎯"),
            (0, 2, "02", "ارتباطات و تاریخچه", "ثبت و پیگیری تمامی تماس‌ها، ایمیل‌ها، جلسات و مکاتبات با مشتریان", "📞"),
            (0, 3, "01", "مشتریان", "مدیریت اطلاعات اشخاص حقیقی و حقوقی، طبقه‌بندی و سطح‌بندی مشتریان", "👥"),

            (1, 0, "05", "پیش فاکتورها و پیشنهادها", "ایجاد و مدیریت پیشنهادهای قیمت و پیش فاکتورها", "📄"),
            (1, 1, "07", "خدمات به مشتری", "مدیریت درخواست‌ها، شکایات و پیگیری خدمات مشتریان", "🎧"),
            (1, 2, "06", "فاکتورها", "مدیریت فاکتورها و وضعیت پرداخت مشتریان", "💳"),
            (1, 3, "08", "سطح‌بندی مشتریان", "تعریف سطوح و گروه‌بندی مشتریان بر اساس معیارهای مختلف", "👤"),

            (2, 0, "09", "تحلیل مشتریان", "تحلیل رفتار، خرید و ارزش طول عمر مشتریان (CLV)", "📊"),
            (2, 1, "11", "فعالیت‌های بازاریابی", "مدیریت وظایف مرتبط با مشتریان و یادآوری‌ها", "📋"),
            (2, 2, "06", "وظایف و پیگیری‌ها", "مدیریت کمپین‌ها، ایمیل مارکتینگ و فعالیت‌های تبلیغاتی", "📢"),
            (2, 3, "12", "اسناد و پیوست‌ها", "مدیریت اسناد، فایل‌ها و پیوست‌های مرتبط با هر مشتری", "📁"),

            (3, 0, "13", "گزارش‌های CRM", "گزارش‌های جامع از عملکرد فروش و رضایت مشتریان", "📈"),
            (3, 1, "14", "داشبورد CRM", "تعریف فیلدهای سفارشی، مراحل فروش و تنظیمات ارتباطات", "⚙"),
            (3, 2, "16", "تنظیمات CRM", "نمای کلی KPIها و شاخص‌های کلیدی ارتباط با مشتریان", "🎛"),
        ]

        for row, col, code, title, desc, icon in submodules:
            card = SubmoduleCard(code=code, title=title, description=desc, icon_symbol=icon)
            grid_layout.addWidget(card, row, col)

        layout.addLayout(grid_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


CRMView = DG02CustomerManagementView
CustomerManagementView = DG02CustomerManagementView
