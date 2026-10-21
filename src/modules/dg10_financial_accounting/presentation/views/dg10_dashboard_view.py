# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG10: Financial & Accounting Dashboard View
چیدمان چپ‌چین (LTR) با متون دقیق فارسی
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen


class ModernChevronRight(QWidget):
    """فلش ناوبری رو به راست > (متناسب با چیدمان LTR)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(14, 18)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#2563EB"), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        painter.drawLine(3, 3, 10, 9)
        painter.drawLine(10, 9, 3, 15)


class FinancialSubmoduleCard(QFrame):
    """کارت زیرمجموعه مالی (LTR + Persian)"""
    def __init__(self, code: str, title: str, description: str, action_text: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("financialCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(120)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(15, 23, 42, 8))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.LeftToRight) 
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(14)

        # ۱. بج شماره (سمت چپ)
        code_label = QLabel(code)
        code_label.setFixedSize(36, 26)
        code_label.setAlignment(Qt.AlignCenter)
        code_label.setStyleSheet("background-color: #F1F5F9; color: #0F172A; font-size: 13px; font-weight: 700; border-radius: 6px;")

        # ۲. متن‌ها (تراز به چپ)
        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)
        text_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignLeft)
        lbl_title.setStyleSheet("font-size: 14px; font-weight: 800; color: #0F172A;")

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setAlignment(Qt.AlignLeft)
        lbl_desc.setStyleSheet("font-size: 11px; color: #64748B; line-height: 1.25;")

        text_layout.addWidget(lbl_title)
        text_layout.addWidget(lbl_desc)

        if action_text:
            lbl_action = QLabel(f"‹ {action_text}") # فلش معکوس برای بازگشت به حس فارسی
            lbl_action.setAlignment(Qt.AlignLeft)
            lbl_action.setStyleSheet("font-size: 11px; font-weight: 700; color: #2563EB; margin-top: 2px;")
            text_layout.addWidget(lbl_action)

        # ۳. آیکون
        icon_label = QLabel(icon_symbol)
        icon_label.setFixedSize(42, 42)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 24px; color: #2563EB; background-color: transparent;")

        # ۴. فلش سمت راست
        arrow_widget = ModernChevronRight(self)

        layout.addWidget(code_label)
        layout.addLayout(text_layout, stretch=1)
        layout.addWidget(icon_label)
        layout.addWidget(arrow_widget)

        self.setStyleSheet("#financialCard { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; } #financialCard:hover { border: 1px solid #3B82F6; background-color: #F8FAFC; }")


class FinancialMetricBox(QFrame):
    """کارت‌های شاخص وضعیت مالی"""
    def __init__(self, value_str: str, label_str: str, icon_symbol: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("metricBox")
        self.setFixedHeight(75)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.LeftToRight)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        val_label = QLabel(value_str)
        val_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        val_label.setStyleSheet("font-size: 16px; font-weight: 800; color: #0F172A;")

        title_vbox = QVBoxLayout()
        title_vbox.setSpacing(1)
        title_vbox.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        
        lbl_title = QLabel(label_str)
        lbl_title.setAlignment(Qt.AlignLeft)
        lbl_title.setStyleSheet("font-size: 11px; font-weight: 600; color: #475569;")
        title_vbox.addWidget(lbl_title)

        if icon_symbol:
            icon_lbl = QLabel(icon_symbol)
            icon_lbl.setAlignment(Qt.AlignLeft)
            icon_lbl.setStyleSheet("font-size: 16px;")
            title_vbox.addWidget(icon_lbl)

        layout.addWidget(val_label)
        layout.addLayout(title_vbox, stretch=1)

        self.setStyleSheet("#metricBox { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; }")


class DG10FinancialAccountingView(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight) # چیدمان LTR
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background-color: #F8FAFC;")
        
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(32, 24, 32, 32)
        layout.setSpacing(20)

        # هدر
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.LeftToRight)
        
        info_vbox = QVBoxLayout()
        info_vbox.setAlignment(Qt.AlignLeft)
        
        lbl_title = QLabel("مدیریت مالی و حسابداری - DG10")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")
        info_vbox.addWidget(lbl_title)
        
        lbl_breadcrumb = QLabel("داشبورد ‹ مدیریت مالی و حسابداری - DG10")
        lbl_breadcrumb.setStyleSheet("font-size: 12px; color: #64748B;")
        info_vbox.addWidget(lbl_breadcrumb)
        
        header_layout.addLayout(info_vbox, stretch=1)
        layout.addWidget(header_container)

        # گرید کارت‌ها (LTR)
        grid_layout = QGridLayout()
        cards_data = [
            {"row": 0, "col": 0, "code": "01", "title": "صدور فاکتور", "desc": "صدور فاکتور فروش، خرید و هزینه ریالی و ارزی", "action": "ثبت فاکتور جدید", "icon": "📄"},
            {"row": 0, "col": 1, "code": "02", "title": "مدیریت دریافت ها", "desc": "ثبت و مدیریت دریافت ها از مشتریان و سایر اشخاص", "action": "مشاهده دریافت ها", "icon": "📥"},
            {"row": 0, "col": 2, "code": "03", "title": "مدیریت پرداخت ها", "desc": "ثبت و مدیریت پرداخت ها به تامین کنندگان و سایر اشخاص", "action": "مشاهده پرداخت ها", "icon": "📤"},
            {"row": 1, "col": 0, "code": "04", "title": "حسابداری ریالی", "desc": "ثبت اسناد حسابداری ریالی، دفتر کل معین و تفصیل", "action": "دفتر کل ریالی", "icon": "🏛️"},
            {"row": 1, "col": 1, "code": "05", "title": "حسابداری ارزی", "desc": "ثبت اسناد ارزی، تبدیل ارز، تعدیل ارزی و تسعیر", "action": "دفتر کل ارزی", "icon": "💱"},
            {"row": 1, "col": 2, "code": "06", "title": "دفتر کل", "desc": "مشاهده دفتر کل، معین و تفصیل به صورت استاندارد", "action": "مشاهده دفتر کل", "icon": "📖"},
            {"row": 2, "col": 0, "code": "07", "title": "سود و زیان", "desc": "گزارش سود و زیان بر اساس دوره های مالی ریالی و ارزی", "action": "مشاهده گزارش", "icon": "📊"},
            {"row": 2, "col": 1, "code": "08", "title": "ترازنامه", "desc": "گزارش ترازنامه و وضعیت مالی شرکت", "action": "مشاهده گزارش", "icon": "⚖️"},
            {"row": 2, "col": 2, "code": "09", "title": "کدینگ مالی", "desc": "مدیریت کدهای حسابداری، مراکز هزینه و پروژه ها", "action": "مدیریت کدینگ", "icon": "🗂️"},
        ]
        for item in cards_data:
            card = FinancialSubmoduleCard(item["code"], item["title"], item["desc"], item["action"], item["icon"])
            grid_layout.addWidget(card, item["row"], item["col"])
        
        layout.addLayout(grid_layout)

        # باکس‌های پایین
        metrics_container = QHBoxLayout()
        metrics_container.setDirection(QHBoxLayout.LeftToRight)
        metrics_data = [
            ("8", "چک های در راه", "📋"),
            ("12", "فاکتورهای معوق", "📑"),
            ("6,720,000,000", "مانده نقدی شرکت (ریال)", "🏦"),
            ("18,760,000,000", "مجموع پرداخت ها (ریال)", "💳"),
            ("25,480,000,000", "مجموع دریافت ها (ریال)", "💵"),
        ]
        for val, lbl, icn in metrics_data:
            box = FinancialMetricBox(val, lbl, icn)
            metrics_container.addWidget(box)
        
        layout.addLayout(metrics_container)
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
