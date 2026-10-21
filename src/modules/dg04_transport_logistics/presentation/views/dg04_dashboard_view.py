# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG04: Transport & Logistics Management Dashboard View
منطبق دقیق با طرح داشبورد حمل و نقل DG-04
کاملاً راست‌به‌چپ (RTL)، ساختار گرید ۳ ستونه و کارت‌های تعاملی
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class TransportSubmoduleCard(QFrame):
    """
    کارت زیرمجموعه حمل و نقل
    ترتیب چیدمان راست به چپ:
    [کد عددی 01] -> [آیکون خطی آبی] -> [عنوان و توضیحات متنی] -> [فلش ناوبری < در چپ]
    """
    def __init__(self, code: str, title: str, description: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("transportCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(105)
        self.setLayoutDirection(Qt.RightToLeft)

        # افکت سایه ملایم مشابه تصویر
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(15, 23, 42, 12))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(14)

        # ۱. بج شماره/کد (سمت راست‌ترین بخش)
        code_label = QLabel(code)
        code_label.setFixedSize(36, 28)
        code_label.setAlignment(Qt.AlignCenter)
        code_label.setStyleSheet("""
            background-color: #F1F5F9;
            color: #0F172A;
            font-size: 13px;
            font-weight: 700;
            border-radius: 6px;
        """)

        # ۲. آیکون خطی آبی
        icon_label = QLabel(icon_symbol)
        icon_label.setFixedSize(42, 42)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("""
            font-size: 24px;
            color: #0284C7;
            background-color: transparent;
        """)

        # ۳. عنوان و متن توضیحات (کاملاً راست‌چین)
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        text_layout.setAlignment(Qt.AlignVCenter | Qt.AlignRight)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #0F172A;")

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_desc.setStyleSheet("font-size: 11px; color: #64748B; line-height: 1.4;")

        text_layout.addWidget(lbl_title)
        text_layout.addWidget(lbl_desc)

        # ۴. فلش نشانگر ناوبری سمت چپ (<)
        arrow_label = QLabel("‹")
        arrow_label.setFixedSize(20, 20)
        arrow_label.setAlignment(Qt.AlignCenter)
        arrow_label.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #94A3B8;
        """)

        layout.addWidget(code_label)
        layout.addWidget(icon_label)
        layout.addLayout(text_layout, stretch=1)
        layout.addWidget(arrow_label)

        self.setStyleSheet("""
            #transportCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #transportCard:hover {
                border: 1px solid #38BDF8;
                background-color: #F8FAFC;
            }
        """)


class DG04TransportLogisticsView(QWidget):
    """ویوی اصلی داشبورد DG-04: مدیریت حمل و نقل"""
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
        layout.setContentsMargins(36, 24, 36, 36)
        layout.setSpacing(24)

        # ==================== هدر ماژول ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(24)

        # اطلاعات هدر (سمت راست)
        info_vbox = QVBoxLayout()
        info_vbox.setSpacing(10)
        info_vbox.setAlignment(Qt.AlignRight)

        # ردیف عنوان و آیکون اصلی ماژول
        title_row = QHBoxLayout()
        title_row.setSpacing(12)
        title_row.setAlignment(Qt.AlignRight)

        module_icon = QLabel("🚚")
        module_icon.setFixedSize(48, 48)
        module_icon.setAlignment(Qt.AlignCenter)
        module_icon.setStyleSheet("""
            background-color: #F0F9FF;
            border: 1px solid #BAE6FD;
            border-radius: 10px;
            font-size: 26px;
            color: #0284C7;
        """)

        lbl_title = QLabel("مدیریت حمل و نقل - DG04")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        title_row.addWidget(lbl_title)
        title_row.addWidget(module_icon)

        # مسیر ناوبری (Breadcrumb)
        lbl_breadcrumb = QLabel("🏠 داشبورد  ›  مدیریت حمل و نقل - DG04")
        lbl_breadcrumb.setStyleSheet("font-size: 12px; color: #64748B;")

        # باکس راهنما و توضیحات
        desc_box = QWidget()
        desc_layout = QHBoxLayout(desc_box)
        desc_layout.setContentsMargins(0, 4, 0, 0)
        desc_layout.setSpacing(8)

        info_icon = QLabel("ℹ")
        info_icon.setFixedSize(22, 22)
        info_icon.setAlignment(Qt.AlignCenter)
        info_icon.setStyleSheet("""
            background-color: #0284C7;
            color: #FFFFFF;
            border-radius: 11px;
            font-size: 13px;
            font-weight: bold;
        """)

        lbl_desc = QLabel(
            "این بخش شامل مدیریت جامع فرآیندهای حمل و نقل در تمامی مدها (زمینی، دریایی، هوایی، ریلی و لنجی)، برنامه‌ریزی، رزرو، رهگیری و اسناد حمل می‌باشد."
        )
        lbl_desc.setStyleSheet("font-size: 13px; color: #475569;")
        lbl_desc.setWordWrap(True)

        desc_layout.addWidget(info_icon)
        desc_layout.addWidget(lbl_desc, stretch=1)

        info_vbox.addLayout(title_row)
        info_vbox.addWidget(lbl_breadcrumb)
        info_vbox.addWidget(desc_box)

        # بنر گرافیکی حمل و چندوجهی سمت چپ
        banner_frame = QFrame()
        banner_frame.setFixedSize(240, 115)
        banner_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #E0F2FE, stop:1 #BAE6FD);
            border: 1px solid #7DD3FC;
            border-radius: 14px;
        """)
        banner_layout = QVBoxLayout(banner_frame)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_icon_lbl = QLabel("✈️ 🚢 🚆 🚛")
        banner_icon_lbl.setAlignment(Qt.AlignCenter)
        banner_icon_lbl.setStyleSheet("font-size: 24px; background: transparent;")
        banner_text_lbl = QLabel("حمل و نقل بین‌المللی چندوجهی")
        banner_text_lbl.setAlignment(Qt.AlignCenter)
        banner_text_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #0369A1; background: transparent;")
        banner_layout.addWidget(banner_icon_lbl)
        banner_layout.addWidget(banner_text_lbl)

        header_layout.addLayout(info_vbox, stretch=1)
        header_layout.addWidget(banner_frame)

        layout.addWidget(header_container)

        # ==================== تب و نشانگر بخش زیرمجموعه‌ها ====================
        section_box = QVBoxLayout()
        section_box.setSpacing(6)
        section_box.setAlignment(Qt.AlignRight)

        lbl_sub_title = QLabel("زیر مجموعه‌ها")
        lbl_sub_title.setStyleSheet("font-size: 17px; font-weight: bold; color: #0F172A;")

        tab_indicator = QFrame()
        tab_indicator.setFixedSize(54, 3)
        tab_indicator.setStyleSheet("background-color: #0284C7; border-radius: 1px;")

        section_box.addWidget(lbl_sub_title)
        section_box.addWidget(tab_indicator)
        layout.addLayout(section_box)

        # ==================== شبکه کارت‌ها (۳ ستونه RTL) ====================
        grid_layout = QGridLayout()
        grid_layout.setSpacing(16)

        # داده‌های دقیق ۱۵ کارت بر اساس تصویر:
        # ستون 0: راست | ستون 1: وسط | ستون 2: چپ
        cards_data = [
            # سطر اول
            (0, 0, "01", "ثبت حمل جدید", "ثبت اطلاعات حمل و ایجاد پرونده حمل جدید", "➕"),
            (0, 1, "02", "برنامه حمل", "برنامه‌ریزی و زمان‌بندی حمل و نقل", "📅"),
            (0, 2, "03", "حمل‌های فعال", "مدیریت و پیگیری حمل‌های در حال انجام", "🚚"),

            # سطر دوم
            (1, 0, "04", "حمل دریایی", "مدیریت حمل و نقل دریایی و خطوط کشتیرانی", "🚢"),
            (1, 1, "05", "حمل ریلی", "مدیریت حمل و نقل ریلی و واگن‌ها", "🚆"),
            (1, 2, "06", "حمل ترکیبی", "مدیریت حمل‌های ترکیبی و چند وجهی", "🔗"),

            # سطر سوم
            (2, 0, "07", "حمل زمینی", "مدیریت حمل و نقل جاده‌ای، کامیون و ناوگان زمینی", "🚛"),
            (2, 1, "08", "رزرو ظرفیت", "رزرو فضا و ظرفیت از شرکت‌های حمل و خطوط", "🔖"),
            (2, 2, "09", "حمل لنجی (باری)", "مدیریت حمل و نقل لنجی و شناورهای باری", "⛵"),

            # سطر چهارم
            (3, 0, "10", "عملیات حمل", "مدیریت عملیات بارگیری، تخلیه، ترانزیت و تحویل", "🏗"),
            (3, 1, "11", "اسناد حمل و بارنامه", "صدور و مدیریت اسناد حمل، بارنامه و نامه‌های بار", "📋"),
            (3, 2, "12", "مسیرها و شبکه حمل", "مدیریت مسیرها، نقاط توقف و شبکه حمل", "📍"),

            # سطر پنجم
            (4, 0, "13", "تنظیمات حمل و نقل", "تنظیمات انواع حمل، تعرفه‌ها، قالب‌ها و پارامترهای سیستم", "⚙"),
            (4, 1, "14", "داشبورد حمل و نقل", "نمای کلی شاخص‌ها و وضعیت حمل و نقل", "📊"),
            (4, 2, "15", "گزارش‌ها و تحلیل حمل", "گزارشات عملیاتی، هزینه‌ای و تحلیلی حمل و نقل", "📈"),
        ]

        for row, col, code, title, desc, icon in cards_data:
            card = TransportSubmoduleCard(code=code, title=title, description=desc, icon_symbol=icon)
            grid_layout.addWidget(card, row, col)

        layout.addLayout(grid_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# شناسه‌های استاندارد جهت اتصال به MainWindow و رجیستری مرکزی
TransportLogisticsView = DG04TransportLogisticsView
DG04DashboardView = DG04TransportLogisticsView
TransportView = DG04TransportLogisticsView
