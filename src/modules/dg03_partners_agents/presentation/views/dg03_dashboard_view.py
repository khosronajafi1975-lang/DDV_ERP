# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG03: Partners & Agents Management Dashboard View
چیدمان کاملاً راست‌به‌چپ (RTL) و گرید ۳ ستونه
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class PartnerSubmoduleCard(QFrame):
    """
    کارت زیرمجموعه شرکا و نمایندگان
    ترتیب از راست به چپ:
    [کد عددی 01] -> [آیکون آبی] -> [عنوان و توضیحات متنی] -> [فاصله کشسان] -> [فلش ناوبری <]
    """
    def __init__(self, code: str, title: str, description: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("partnerCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(105)
        self.setLayoutDirection(Qt.RightToLeft)

        # سایه ملایم و دقیق مشابه طرح
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(15, 23, 42, 12))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(14)

        # ۱. نشانگر عددی کد (سمت راست)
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

        # ۲. آیکون آبی خطی
        icon_label = QLabel(icon_symbol)
        icon_label.setFixedSize(42, 42)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("""
            font-size: 22px;
            color: #0284C7;
            background-color: transparent;
        """)

        # ۳. عنوان و متن توضیحات (راست‌چین)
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

        # ۴. فلش نشانگر سمت چپ (<)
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
            #partnerCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #partnerCard:hover {
                border: 1px solid #38BDF8;
                background-color: #F8FAFC;
            }
        """)


class DG03PartnersAgentsView(QWidget):
    """ویوی اصلی داشبورد DG-03: مدیریت شرکا و نمایندگان"""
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

        info_vbox = QVBoxLayout()
        info_vbox.setSpacing(10)
        info_vbox.setAlignment(Qt.AlignRight)

        lbl_title = QLabel("›  مدیریت شرکا و نمایندگان - DG03")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        lbl_breadcrumb = QLabel("🏠 داشبورد  ›  DG03 - مدیریت شرکا و نمایندگان")
        lbl_breadcrumb.setStyleSheet("font-size: 12px; color: #64748B;")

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
            "این بخش شامل مدیریت اطلاعات شرکا، نمایندگان، کارگزاران، خطوط حمل و نقل، شرکت‌های همکار و شبکه نمایندگی در داخل و خارج از کشور می‌باشد."
        )
        lbl_desc.setStyleSheet("font-size: 13px; color: #475569;")
        lbl_desc.setWordWrap(True)

        desc_layout.addWidget(info_icon)
        desc_layout.addWidget(lbl_desc, stretch=1)

        info_vbox.addWidget(lbl_title)
        info_vbox.addWidget(lbl_breadcrumb)
        info_vbox.addWidget(desc_box)

        # بنر گرافیکی شرکا سمت چپ
        banner_frame = QFrame()
        banner_frame.setFixedSize(230, 115)
        banner_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #E0F2FE, stop:1 #BAE6FD);
            border: 1px solid #7DD3FC;
            border-radius: 14px;
        """)
        banner_layout = QVBoxLayout(banner_frame)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_icon_lbl = QLabel("🤝 🌐 🚢")
        banner_icon_lbl.setAlignment(Qt.AlignCenter)
        banner_icon_lbl.setStyleSheet("font-size: 26px; background: transparent;")
        banner_text_lbl = QLabel("شبکه بین‌المللی شرکا")
        banner_text_lbl.setAlignment(Qt.AlignCenter)
        banner_text_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #0369A1; background: transparent;")
        banner_layout.addWidget(banner_icon_lbl)
        banner_layout.addWidget(banner_text_lbl)

        header_layout.addLayout(info_vbox, stretch=1)
        header_layout.addWidget(banner_frame)

        layout.addWidget(header_container)

        # ==================== عنوان بخش زیرمجموعه‌ها ====================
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

        # ==================== گرید ۳ ستونه (RTL) ====================
        grid_layout = QGridLayout()
        grid_layout.setSpacing(16)

        # داده‌های ۱۵ کارت منطبق بر چیدمان
        cards_data = [
            # سطر ۱
            (0, 0, "01", "شرکای تجاری", "مدیریت اطلاعات شرکای تجاری داخلی و خارجی", "👥"),
            (0, 1, "02", "نمایندگان", "مدیریت نمایندگان فروش و خدمات در کشورها و مناطق مختلف", "🚩"),
            (0, 2, "03", "کارگزاران و فورواردرها", "مدیریت کارگزاران حمل و نقل و فورواردهای بین‌المللی", "🌐"),

            # سطر ۲
            (1, 0, "04", "خطوط حمل و نقل", "مدیریت خطوط کشتیرانی، هوایی، ریلی و جاده‌ای", "🚢"),
            (1, 1, "05", "شرکت‌های همکار", "مدیریت شرکت‌های همکار در زنجیره حمل و اجرا", "🤝"),
            (1, 2, "06", "شبکه نمایندگی", "مدیریت ساختار شبکه نمایندگی و پوشش جغرافیایی", "🕸"),

            # سطر ۳
            (2, 0, "07", "قراردادها و توافقنامه‌ها", "ثبت و مدیریت قراردادها و توافقنامه‌های همکاری", "📝"),
            (2, 1, "08", "ارزیابی عملکرد شرکا", "ارزیابی عملکرد شرکا و نمایندگان بر اساس KPI", "📈"),
            (2, 2, "09", "کمیسیون و پورسانت", "تعریف و محاسبه کمیسیون و پورسانت شرکا و نمایندگان", "％"),

            # سطر ۴
            (3, 0, "10", "اعتبارسنجی شرکا", "اعتبارسنجی و رتبه‌بندی شرکا و نمایندگان", "🛡"),
            (3, 1, "11", "اسناد و مدارک شرکا", "مدیریت مدارک، مجوزها و اسناد شرکا و نمایندگان", "📁"),
            (3, 2, "12", "پرداخت‌ها به شرکا", "مدیریت پرداخت‌ها، تسویه حساب‌ها و حساب شرکا", "💲"),

            # سطر ۵
            (4, 0, "13", "ارتباطات و مکاتبات", "مدیریت مکاتبات، ایمیل‌ها و اطلاعیه‌های مرتبط با شرکا", "✉"),
            (4, 1, "14", "فرصت‌های همکاری", "ثبت و پیگیری فرصت‌های همکاری جدید", "🎯"),
            (4, 2, "15", "گزارش‌ها و تحلیل‌ها", "گزارش‌ها و تحلیل‌های جامع از عملکرد شرکا و نمایندگان", "📊"),
        ]

        for row, col, code, title, desc, icon in cards_data:
            card = PartnerSubmoduleCard(code=code, title=title, description=desc, icon_symbol=icon)
            grid_layout.addWidget(card, row, col)

        layout.addLayout(grid_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# نام‌گذاری‌های استاندارد برای ایمپورت
PartnersAgentsView = DG03PartnersAgentsView
DG03DashboardView = DG03PartnersAgentsView
