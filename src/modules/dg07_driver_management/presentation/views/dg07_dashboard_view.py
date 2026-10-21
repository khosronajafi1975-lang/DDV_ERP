# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG07: Driver Management Dashboard View
طراحی کاملاً وفادار به طرح UI مدیریت رانندگان DG-07
رعایت ۱۰۰٪ راست‌چین فیزیکی کارت‌ها و شبکه‌ی ۳ ستونه
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen


class ModernChevronLeft(QWidget):
    """رسم فلش شیک ناوبری سمت چپ مطابق رابط کاربری تصویر"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(16, 20)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#1D4ED8"), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        # رسم کاراکتر <
        painter.drawLine(10, 4, 4, 10)
        painter.drawLine(4, 10, 10, 16)


class DriverSubmoduleCard(QFrame):
    """
    کارت زیرمجموعه مدیریت رانندگان
    چیدمان دقیق از راست به چپ:
    [بج شماره 01]  [آیکون خطی]  [متن عنوان و توضیح]  [فاصله‌انداز]  [فلش ناوبری <]
    """
    def __init__(self, code: str, title: str, description: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("driverCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(102)

        # سایه نرم مطابق تصویر
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(16)
        shadow.setColor(QColor(15, 23, 42, 10))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)  # تضمین مطلق جهت راست به چپ
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        # ۱. نشانگر شماره/کد (سمت راست‌ترین المان)
        code_label = QLabel(code)
        code_label.setFixedSize(38, 28)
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
        icon_label.setFixedSize(40, 40)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("""
            font-size: 22px;
            color: #1D4ED8;
            background-color: transparent;
        """)

        # ۳. بخش متن‌ها (عنوان و توضیحات کاملاً تراز به راست)
        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)
        text_layout.setAlignment(Qt.AlignVCenter | Qt.AlignRight)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #0F172A;")

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_desc.setStyleSheet("font-size: 11px; color: #64748B; line-height: 1.3;")

        text_layout.addWidget(lbl_title)
        text_layout.addWidget(lbl_desc)

        # ۴. فلش نشانگر ناوبری در سمت چپ
        arrow_widget = ModernChevronLeft(self)

        # درج کنترل‌شده المان‌ها به ترتیب از راست به چپ:
        layout.addWidget(code_label)
        layout.addWidget(icon_label)
        layout.addLayout(text_layout, stretch=1)
        layout.addWidget(arrow_widget)

        self.setStyleSheet("""
            #driverCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #driverCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class DG07DriverManagementView(QWidget):
    """ویوی اصلی داشبورد DG-07: مدیریت رانندگان"""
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
        layout.setSpacing(22)

        # ==================== هدر ماژول ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.RightToLeft)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(24)

        # بخش اطلاعات هدر (سمت راست)
        info_vbox = QVBoxLayout()
        info_vbox.setSpacing(10)
        info_vbox.setAlignment(Qt.AlignRight)

        # سطر عنوان و آیکون هدر
        title_row = QHBoxLayout()
        title_row.setDirection(QHBoxLayout.RightToLeft)
        title_row.setSpacing(12)
        title_row.setAlignment(Qt.AlignRight)

        module_icon = QLabel("👨‍✈️")
        module_icon.setFixedSize(54, 54)
        module_icon.setAlignment(Qt.AlignCenter)
        module_icon.setStyleSheet("""
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 12px;
            font-size: 28px;
            color: #1D4ED8;
        """)

        lbl_title = QLabel("مدیریت رانندگان - DG07  ‹")
        lbl_title.setStyleSheet("font-size: 23px; font-weight: 800; color: #0F172A;")

        title_row.addWidget(module_icon)
        title_row.addWidget(lbl_title)
        title_row.addStretch()

        # مسیر ناوبری
        lbl_breadcrumb = QLabel("🏠 داشبورد  ‹  مدیریت رانندگان - DG07")
        lbl_breadcrumb.setAlignment(Qt.AlignRight)
        lbl_breadcrumb.setStyleSheet("font-size: 12px; color: #64748B;")

        # باکس توضیحات و راهنما
        desc_box = QWidget()
        desc_layout = QHBoxLayout(desc_box)
        desc_layout.setDirection(QHBoxLayout.RightToLeft)
        desc_layout.setContentsMargins(0, 4, 0, 0)
        desc_layout.setSpacing(8)

        info_icon = QLabel("ℹ")
        info_icon.setFixedSize(22, 22)
        info_icon.setAlignment(Qt.AlignCenter)
        info_icon.setStyleSheet("""
            background-color: #2563EB;
            color: #FFFFFF;
            border-radius: 11px;
            font-size: 13px;
            font-weight: bold;
        """)

        lbl_desc = QLabel(
            "این بخش شامل کلیه اطلاعات رانندگان، مدارک اعتبار، وضعیت پوشش بیمه‌ای، سوابق فعالیت و ارزیابی عملکرد می‌باشد."
        )
        lbl_desc.setAlignment(Qt.AlignRight)
        lbl_desc.setStyleSheet("font-size: 13px; color: #475569;")
        lbl_desc.setWordWrap(True)

        desc_layout.addWidget(info_icon)
        desc_layout.addWidget(lbl_desc, stretch=1)

        info_vbox.addLayout(title_row)
        info_vbox.addWidget(lbl_breadcrumb)
        info_vbox.addWidget(desc_box)

        # تصویر و بنر گرافیکی راننده و ناوگان (سمت چپ)
        banner_frame = QFrame()
        banner_frame.setFixedSize(250, 115)
        banner_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #DBEAFE, stop:1 #BFDBFE);
            border: 1px solid #93C5FD;
            border-radius: 14px;
        """)
        banner_layout = QVBoxLayout(banner_frame)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_icons = QLabel("🚚 📋 👤")
        banner_icons.setAlignment(Qt.AlignCenter)
        banner_icons.setStyleSheet("font-size: 26px; background: transparent;")
        banner_text = QLabel("سامانه جامع مدیریت و ارزیابی رانندگان")
        banner_text.setAlignment(Qt.AlignCenter)
        banner_text.setStyleSheet("font-size: 12px; font-weight: bold; color: #1E40AF; background: transparent;")
        banner_layout.addWidget(banner_icons)
        banner_layout.addWidget(banner_text)

        header_layout.addLayout(info_vbox, stretch=1)
        header_layout.addWidget(banner_frame)

        layout.addWidget(header_container)

        # ==================== تب زیرمجموعه‌ها ====================
        section_box = QVBoxLayout()
        section_box.setSpacing(6)
        section_box.setAlignment(Qt.AlignRight)

        lbl_sub_title = QLabel("زیر مجموعه‌ها")
        lbl_sub_title.setAlignment(Qt.AlignRight)
        lbl_sub_title.setStyleSheet("font-size: 17px; font-weight: 800; color: #0F172A;")

        tab_indicator = QFrame()
        tab_indicator.setFixedSize(60, 3)
        tab_indicator.setStyleSheet("background-color: #2563EB; border-radius: 1px;")

        section_box.addWidget(lbl_sub_title)
        section_box.addWidget(tab_indicator)
        layout.addLayout(section_box)

        # ==================== شبکه کارت‌ها (۳ ستون فیزیکی) ====================
        grid_layout = QGridLayout()
        grid_layout.setSpacing(16)

        # تعریف داده‌های کارت‌ها:
        # برای تضمین قرارگیری قطعی در ستون راست / وسط / چپ تصویر:
        # Col 0 در چیدمان راست‌چین = ستون راست
        # Col 1 = ستون وسط
        # Col 2 = ستون چپ
        cards_layout_matrix = [
            # سطر 1
            {"row": 0, "col": 0, "code": "01", "title": "فهرست رانندگان", "desc": "مشاهده و مدیریت اطلاعات کلیه رانندگان", "icon": "👤"},
            {"row": 0, "col": 1, "code": "02", "title": "ثبت راننده جدید", "desc": "ثبت اطلاعات هویتی، تماس و اطلاعات پایه راننده", "icon": "👤⁺"},
            {"row": 0, "col": 2, "code": "03", "title": "مدارک و گواهینامه‌ها", "desc": "مدیریت مدارک، گواهینامه‌ها و تاریخ اعتبار", "icon": "📑"},

            # سطر 2
            {"row": 1, "col": 0, "code": "04", "title": "وضعیت پوشش بیمه‌ای", "desc": "مدیریت بیمه‌های شخص ثالث، تامین اجتماعی و بیمه تکمیلی", "icon": "🛡️"},
            {"row": 1, "col": 1, "code": "05", "title": "سوابق فعالیت و ماموریت‌ها", "desc": "تاریخچه ماموریت‌ها، مسیرها و عملکرد راننده", "icon": "📋"},
            {"row": 1, "col": 2, "code": "06", "title": "ناوگان و تخصیص خودرو", "desc": "مدیریت تخصیص خودروها و تریلرها به رانندگان", "icon": "🚚"},

            # سطر 3
            {"row": 2, "col": 0, "code": "07", "title": "ارزیابی و امتیازدهی", "desc": "ارزیابی عملکرد رانندگان و سیستم امتیازدهی", "icon": "⭐"},
            {"row": 2, "col": 1, "code": "08", "title": "سوابق تخلفات و حوادث", "desc": "ثبت و پیگیری تخلفات، حوادث و گزارش‌های انضباطی", "icon": "⚠️"},
            {"row": 2, "col": 2, "code": "09", "title": "پرداخت‌ها و تسویه حساب", "desc": "مدیریت پرداخت‌ها، دستمزدها و تسویه حساب رانندگان", "icon": "👛"},

            # سطر 4
            {"row": 3, "col": 0, "code": "10", "title": "برنامه کاری و شیفت‌ها", "desc": "برنامه‌ریزی کاری، شیفت‌ها و زمان‌بندی رانندگان", "icon": "📅"},
            {"row": 3, "col": 1, "code": "11", "title": "سلامت و معاینات پزشکی", "desc": "مدیریت معاینات دوره‌ای و گواهی سلامت", "icon": "🩺"},
            {"row": 3, "col": 2, "code": "12", "title": "مهارت‌ها و دوره‌های آموزشی", "desc": "ثبت دوره‌های آموزشی و گواهینامه‌های مهارتی رانندگان", "icon": "🎓"},

            # سطر 5
            {"row": 4, "col": 0, "code": "13", "title": "هشدارها و یادآورها", "desc": "یادآوری تمدید مدارک، بیمه‌ها و معاینات دوره‌ای", "icon": "🔔"},
            {"row": 4, "col": 1, "code": "14", "title": "گزارش‌ها و تحلیل‌ها", "desc": "گزارش‌های تحلیلی عملکرد، هزینه‌ها و فعالیت رانندگان", "icon": "📊"},
            {"row": 4, "col": 2, "code": "15", "title": "تنظیمات رانندگان", "desc": "تعریف سطوح دسترسی، نقش‌ها و تنظیمات مرتبط", "icon": "⚙️"},
        ]

        for item in cards_layout_matrix:
            card = DriverSubmoduleCard(
                code=item["code"],
                title=item["title"],
                description=item["desc"],
                icon_symbol=item["icon"]
            )
            grid_layout.addWidget(card, item["row"], item["col"])

        layout.addLayout(grid_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# نام‌گذاری‌های استاندارد برای یکپارچه‌سازی در MainWindow
DriverManagementView = DG07DriverManagementView
DG07DashboardView = DG07DriverManagementView
DriversView = DG07DriverManagementView
