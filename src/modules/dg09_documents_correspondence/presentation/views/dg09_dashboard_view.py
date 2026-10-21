# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG09: Documents & Correspondence Dashboard View
طراحی کاملاً وفادار به تصویر DG-09 با چیدمان راست‌چین (RTL)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen


class ModernChevronLeft(QWidget):
    """فلش ناوبری باریک سمت چپ کارت‌ها (RTL)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(14, 18)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#2563EB"), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        # فلش رو به چپ <
        painter.drawLine(10, 3, 3, 9)
        painter.drawLine(3, 9, 10, 15)


class DocumentSubmoduleCard(QFrame):
    """
    کارت زیرمجموعه اسناد (RTL):
    [فلش <] + [آیکون] + [متن‌ها تراز راست] + [بج شماره]
    """
    def __init__(self, code: str, title: str, description: str, action_text: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("documentCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(120)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(15, 23, 42, 8))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft) # راست‌چین
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(14)

        # ۱. بج شماره (سمت راست)
        code_label = QLabel(code)
        code_label.setFixedSize(36, 26)
        code_label.setAlignment(Qt.AlignCenter)
        code_label.setStyleSheet("""
            background-color: #F1F5F9;
            color: #0F172A;
            font-size: 13px;
            font-weight: 700;
            border-radius: 6px;
        """)

        # ۲. متن‌ها (تراز به راست)
        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)
        text_layout.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight)
        lbl_title.setStyleSheet("font-size: 14px; font-weight: 800; color: #0F172A;")

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setAlignment(Qt.AlignRight)
        lbl_desc.setStyleSheet("font-size: 11px; color: #64748B; line-height: 1.25;")

        text_layout.addWidget(lbl_title)
        text_layout.addWidget(lbl_desc)

        if action_text:
            lbl_action = QLabel(f"‹ {action_text}")
            lbl_action.setAlignment(Qt.AlignRight)
            lbl_action.setStyleSheet("font-size: 11px; font-weight: 700; color: #2563EB; margin-top: 2px;")
            text_layout.addWidget(lbl_action)

        # ۳. آیکون آبی
        icon_label = QLabel(icon_symbol)
        icon_label.setFixedSize(42, 42)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 24px; color: #2563EB; background-color: transparent;")

        # ۴. فلش سمت چپ
        arrow_widget = ModernChevronLeft(self)

        layout.addWidget(code_label)
        layout.addLayout(text_layout, stretch=1)
        layout.addWidget(icon_label)
        layout.addWidget(arrow_widget)

        self.setStyleSheet("""
            #documentCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #documentCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class DocumentMetricBox(QFrame):
    """کارت‌های شاخص عملکرد در انتهای صفحه (RTL)"""
    def __init__(self, value_str: str, label_str: str, icon_symbol: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("metricBox")
        self.setFixedHeight(75)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft) # راست‌چین
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        val_label = QLabel(value_str)
        val_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        val_label.setStyleSheet("font-size: 16px; font-weight: 800; color: #0F172A;")

        title_vbox = QVBoxLayout()
        title_vbox.setSpacing(1)
        title_vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        lbl_title = QLabel(label_str)
        lbl_title.setAlignment(Qt.AlignRight)
        lbl_title.setStyleSheet("font-size: 11px; font-weight: 600; color: #475569;")
        title_vbox.addWidget(lbl_title)

        if icon_symbol:
            icon_lbl = QLabel(icon_symbol)
            icon_lbl.setAlignment(Qt.AlignRight)
            icon_lbl.setStyleSheet("font-size: 16px;")
            title_vbox.addWidget(icon_lbl)

        layout.addWidget(val_label)
        layout.addLayout(title_vbox, stretch=1)

        self.setStyleSheet("""
            #metricBox {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)


class DG09DocumentsCorrespondenceView(QWidget):
    """داشبورد مدیریت اسناد و مکاتبات DG09 - نسخه RTL"""
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.setLayoutDirection(Qt.RightToLeft) # کل صفحه راست‌چین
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
        layout.setContentsMargins(32, 24, 32, 32)
        layout.setSpacing(20)

        # ==================== هدر (RTL) ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.RightToLeft)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(24)

        # اطلاعات هدر (سمت راست)
        info_vbox = QVBoxLayout()
        info_vbox.setSpacing(8)
        info_vbox.setAlignment(Qt.AlignRight)

        lbl_title = QLabel("مدیریت اسناد و مکاتبات - DG09")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        lbl_breadcrumb = QLabel("داشبورد  ›  مدیریت اسناد و مکاتبات - DG09  🏠")
        lbl_breadcrumb.setAlignment(Qt.AlignRight)
        lbl_breadcrumb.setStyleSheet("font-size: 12px; color: #64748B;")

        lbl_desc = QLabel("این بخش برای ثبت، مدیریت، کنترل، اعتبارسنچی و آرشیو انواع اسناد و مکاتبات حمل و نقل بین المللی طراحی شده است.")
        lbl_desc.setAlignment(Qt.AlignRight)
        lbl_desc.setStyleSheet("font-size: 13px; color: #475569;")

        info_vbox.addWidget(lbl_title)
        info_vbox.addWidget(lbl_breadcrumb)
        info_vbox.addWidget(lbl_desc)

        # بنر گرافیکی (سمت چپ هدر)
        banner_frame = QFrame()
        banner_frame.setFixedSize(260, 110)
        banner_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #DBEAFE, stop:1 #BFDBFE);
            border: 1px solid #93C5FD;
            border-radius: 14px;
        """)
        banner_layout = QVBoxLayout(banner_frame)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_icons = QLabel("📁 📄 📋")
        banner_icons.setAlignment(Qt.AlignCenter)
        banner_icons.setStyleSheet("font-size: 24px; background: transparent;")
        banner_text = QLabel("Documents & Correspondence")
        banner_text.setAlignment(Qt.AlignCenter)
        banner_text.setStyleSheet("font-size: 11px; font-weight: bold; color: #1E40AF; background: transparent;")
        banner_layout.addWidget(banner_icons)
        banner_layout.addWidget(banner_text)

        header_layout.addLayout(info_vbox, stretch=1)
        header_layout.addWidget(banner_frame)

        layout.addWidget(header_container)

        # ==================== شبکه کارت‌ها (۳ ستونه RTL) ====================
        grid_layout = QGridLayout()
        grid_layout.setSpacing(16)

        cards_data = [
            {"row": 0, "col": 0, "code": "01", "title": "ثبت سند جدید", "desc": "ثبت انواع اسناد حمل و نقل بارنامه، CMR، فاکتورها، بیمه نامه و ...", "action": "ثبت سند", "icon": "📄"},
            {"row": 0, "col": 1, "code": "02", "title": "مدیریت اسناد", "desc": "مشاهده، ویرایش و مدیریت همه اسناد ثبت شده", "action": "مشاهده اسناد", "icon": "📁"},
            {"row": 0, "col": 2, "code": "03", "title": "آرشیو و بایگانی اسناد", "desc": "آرشیو اسناد قدیمی و بازیابی بر اساس تاریخ و نوع سند", "action": "مرور آرشیو", "icon": "📦"},

            {"row": 1, "col": 0, "code": "04", "title": "اعتبارسنچی اسناد", "desc": "کنترل اعتبار و صحت اسناد و انقضا مجوزها و بیمه‌نامه‌ها", "action": "اعتبارسنچی", "icon": "🛡️"},
            {"row": 1, "col": 1, "code": "05", "title": "مکاتبات و نامه‌ها", "desc": "ثبت و مدیریت مکاتبات داخلی و خارجی شرکت", "action": "مدیریت مکاتبات", "icon": "✉️"},
            {"row": 1, "col": 2, "code": "06", "title": "ویرایش قالب‌ها و فرم‌ها", "desc": "مدیریت و طراحی قالب‌های سند، نامه و مکاتبات", "action": "مدیریت قالب‌ها", "icon": "📝"},

            {"row": 2, "col": 0, "code": "07", "title": "کنترل نسخه و بازنگری", "desc": "مدیریت نسخه‌های مختلف اسناد و تاریخچه تغییرات", "action": "تاریخچه نسخه‌ها", "icon": "📋"},
            {"row": 2, "col": 1, "code": "08", "title": "جستجوی پیشرفته", "desc": "جستجو در اسناد، کلمات کلیدی، شماره سند و معیارهای دیگر", "action": "جستجوی اسناد", "icon": "🔍"},
            {"row": 2, "col": 2, "code": "09", "title": "گزارش‌های اسناد", "desc": "گزارش آمار اسناد، وضعیت اعتبار، کمبودها و هشدارها", "action": "مشاهده گزارش‌ها", "icon": "📊"},
        ]

        for item in cards_data:
            card = DocumentSubmoduleCard(
                code=item["code"],
                title=item["title"],
                description=item["desc"],
                action_text=item["action"],
                icon_symbol=item["icon"]
            )
            grid_layout.addWidget(card, item["row"], item["col"])

        layout.addLayout(grid_layout)

        # ==================== باکس‌های شاخص پایین (RTL) ====================
        metrics_container = QWidget()
        metrics_layout = QHBoxLayout(metrics_container)
        metrics_layout.setDirection(QHBoxLayout.RightToLeft) # راست‌چین
        metrics_layout.setSpacing(12)

        metrics_data = [
            ("1,248", "کل اسناد ثبت شده", "📄"),
            ("235", "اسناد با اعتبار منقضی", "⚠️"),
            ("87", "اسناد در انتظار تایید", "⏳"),
            ("56", "اسناد نیازمند بازنگری", "🔄"),
            ("34", "نامه‌های ارسالی امروز", "📤"),
            ("12", "نامه‌های دریافتی امروز", "📥"),
            ("خلاصه امروز", "سه‌شنبه ۳۰ تیر ۱۴۰۴", "📅"),
        ]

        for val, lbl, icn in metrics_data:
            box = DocumentMetricBox(val, lbl, icn)
            metrics_layout.addWidget(box, stretch=1)

        layout.addWidget(metrics_container)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)

# استانداردسازی نام کلاس برای فراخوانی
DocumentsCorrespondenceView = DG09DocumentsCorrespondenceView
