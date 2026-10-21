# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG11: Treasury Management Dashboard View
طراحی دقیق و ۱۰۰٪ منطبق با تصویر مرجع DG-11 (چیدمان راست‌چین RTL)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen


class TopKpiCard(QFrame):
    """کارت‌های آمار و شاخص‌های بالای صفحه (۵ عدد با چیدمان راست‌چین)"""
    def __init__(self, title: str, main_val: str, unit: str, icon_symbol: str, is_green: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("topKpiCard")
        self.setFixedHeight(95)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        # متن و مقادیر (راست‌چین)
        text_vbox = QVBoxLayout()
        text_vbox.setSpacing(3)
        text_vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight)
        lbl_title.setStyleSheet("font-size: 11px; color: #475569; font-weight: 600;")
        text_vbox.addWidget(lbl_title)

        val_color = "#16A34A" if is_green else "#0F172A"
        lbl_val = QLabel(main_val)
        lbl_val.setAlignment(Qt.AlignRight)
        lbl_val.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {val_color};")
        text_vbox.addWidget(lbl_val)

        if unit:
            lbl_unit = QLabel(unit)
            lbl_unit.setAlignment(Qt.AlignRight)
            lbl_unit.setStyleSheet("font-size: 10px; color: #64748B; font-weight: 600;")
            text_vbox.addWidget(lbl_unit)

        # آیکون دایره‌ای سمت چپ کارت
        icon_lbl = QLabel(icon_symbol)
        icon_lbl.setFixedSize(42, 42)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet("""
            background-color: #F1F5F9;
            color: #1E3A8A;
            font-size: 20px;
            border-radius: 21px;
            border: 1px solid #E2E8F0;
        """)

        layout.addLayout(text_vbox, stretch=1)
        layout.addWidget(icon_lbl)

        self.setStyleSheet("""
            #topKpiCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)


class TreasuryOperationCard(QFrame):
    """
    کارت عملیاتی خزانه‌داری (۱۰ کارت در گرید ۵ ستونه):
    شامل شماره کارت، عنوان، توضیحات، آیکون میانی و دکمه لینک اقدام در پایین
    """
    def __init__(self, code: str, title: str, description: str, action_text: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("operationCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(175)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        # هدر کارت: بج کد (سمت چپ) + عنوان (سمت راست)
        header_layout = QHBoxLayout()
        header_layout.setDirection(QHBoxLayout.RightToLeft)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_title.setStyleSheet("font-size: 13px; font-weight: 800; color: #0F172A;")

        lbl_code = QLabel(code)
        lbl_code.setFixedSize(28, 22)
        lbl_code.setAlignment(Qt.AlignCenter)
        lbl_code.setStyleSheet("""
            background-color: #F8FAFC;
            color: #2563EB;
            font-size: 11px;
            font-weight: 800;
            border-radius: 4px;
            border: 1px solid #E2E8F0;
        """)

        header_layout.addWidget(lbl_title, stretch=1)
        header_layout.addWidget(lbl_code)
        layout.addLayout(header_layout)

        # بخش میانی: آیکون بزرگ + متن توضیح
        mid_layout = QHBoxLayout()
        mid_layout.setDirection(QHBoxLayout.RightToLeft)
        mid_layout.setSpacing(8)

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_desc.setStyleSheet("font-size: 10px; color: #64748B; line-height: 1.3;")

        lbl_icon = QLabel(icon_symbol)
        lbl_icon.setFixedSize(40, 40)
        lbl_icon.setAlignment(Qt.AlignCenter)
        lbl_icon.setStyleSheet("font-size: 24px; color: #1E40AF; background: transparent;")

        mid_layout.addWidget(lbl_desc, stretch=1)
        mid_layout.addWidget(lbl_icon)
        layout.addLayout(mid_layout, stretch=1)

        # اقدام / لینک زیر کارت
        lbl_action = QLabel(f"‹  {action_text}")
        lbl_action.setAlignment(Qt.AlignCenter)
        lbl_action.setStyleSheet("""
            font-size: 11px;
            font-weight: 700;
            color: #2563EB;
            padding-top: 4px;
        """)
        layout.addWidget(lbl_action)

        self.setStyleSheet("""
            #operationCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #operationCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class BottomSummaryCard(QFrame):
    """کارت‌های خلاصه عملکرد انتهای صفحه با ردیف ریالی و ارزی (RTL)"""
    def __init__(self, title: str, rial_val: str, usd_val: str, icon_symbol: str, is_red: bool = False, is_today: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("summaryCard")
        self.setFixedHeight(88)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)

        # متن‌ها
        vbox = QVBoxLayout()
        vbox.setSpacing(3)
        vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight)
        lbl_title.setStyleSheet("font-size: 11px; font-weight: 700; color: #475569;")
        vbox.addWidget(lbl_title)

        val_color = "#DC2626" if is_red else ("#16A34A" if is_today is False and "پرداخت" not in title else "#0F172A")

        if is_today:
            lbl_date = QLabel(rial_val)
            lbl_date.setAlignment(Qt.AlignRight)
            lbl_date.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
            vbox.addWidget(lbl_date)
        else:
            lbl_rial = QLabel(f"{rial_val}  ریال" if rial_val else "")
            lbl_rial.setAlignment(Qt.AlignRight)
            lbl_rial.setStyleSheet(f"font-size: 12px; font-weight: 800; color: {val_color};")
            vbox.addWidget(lbl_rial)

            if usd_val:
                lbl_usd = QLabel(f"USD  {usd_val}")
                lbl_usd.setAlignment(Qt.AlignRight)
                lbl_usd.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {val_color};")
                vbox.addWidget(lbl_usd)

        # آیکون
        icon_lbl = QLabel(icon_symbol)
        icon_lbl.setFixedSize(36, 36)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_color = "#DC2626" if is_red else "#2563EB"
        icon_lbl.setStyleSheet(f"""
            font-size: 18px;
            color: {icon_color};
            background-color: #F8FAFC;
            border-radius: 18px;
            border: 1px solid #E2E8F0;
        """)

        layout.addLayout(vbox, stretch=1)
        layout.addWidget(icon_lbl)

        self.setStyleSheet("""
            #summaryCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)


class DG11TreasuryView(QWidget):
    """نمای داشبورد مدیریت خزانه‌داری DG-11"""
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
        layout.setSpacing(16)

        # ==================== هدر و بنر ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.RightToLeft)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(24)

        # بخش اطلاعات هدر (راست)
        header_info = QVBoxLayout()
        header_info.setSpacing(6)
        header_info.setAlignment(Qt.AlignRight)

        title_row = QHBoxLayout()
        title_row.setDirection(QHBoxLayout.RightToLeft)
        
        lbl_icon_safe = QLabel("🏦")
        lbl_icon_safe.setFixedSize(48, 48)
        lbl_icon_safe.setAlignment(Qt.AlignCenter)
        lbl_icon_safe.setStyleSheet("""
            background-color: #EFF6FF;
            border: 1.5px solid #BFDBFE;
            border-radius: 12px;
            font-size: 26px;
        """)

        titles_vbox = QVBoxLayout()
        titles_vbox.setSpacing(2)
        lbl_title = QLabel("مدیریت خزانه‌داری - DG11")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        lbl_nav = QLabel("داشبورد  ›  مدیریت خزانه‌داری - DG11  🏠")
        lbl_nav.setStyleSheet("font-size: 11px; color: #64748B;")

        titles_vbox.addWidget(lbl_title)
        titles_vbox.addWidget(lbl_nav)

        title_row.addWidget(lbl_icon_safe)
        title_row.addLayout(titles_vbox)
        title_row.addStretch()
        header_info.addLayout(title_row)

        # نوار اعلان آبی (توضیح سیستم)
        info_banner = QFrame()
        info_banner.setStyleSheet("""
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 10px;
        """)
        info_banner_layout = QHBoxLayout(info_banner)
        info_banner_layout.setDirection(QHBoxLayout.RightToLeft)
        info_banner_layout.setContentsMargins(14, 8, 14, 8)

        lbl_i_icon = QLabel("ℹ️")
        lbl_i_icon.setStyleSheet("font-size: 16px; background: transparent;")
        lbl_desc = QLabel("مدیریت جامع جریان‌های نقدی، صندوق‌های ارزی و ریالی، حساب‌های بانکی، نقدینگی، پیش‌بینی وجوه و کنترل روزانه خزانه.")
        lbl_desc.setStyleSheet("font-size: 12px; color: #1E3A8A; font-weight: 500; background: transparent;")

        info_banner_layout.addWidget(lbl_i_icon)
        info_banner_layout.addWidget(lbl_desc, stretch=1)
        header_info.addWidget(info_banner)

        # بنر گرافیکی خزانه‌داری (سمت چپ هدر)
        left_banner = QFrame()
        left_banner.setFixedSize(270, 115)
        left_banner.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #DBEAFE, stop:1 #BFDBFE);
            border: 1px solid #93C5FD;
            border-radius: 14px;
        """)
        b_layout = QVBoxLayout(left_banner)
        b_layout.setAlignment(Qt.AlignCenter)
        b_icon = QLabel("🏛️  🪙  📈  🔒")
        b_icon.setAlignment(Qt.AlignCenter)
        b_icon.setStyleSheet("font-size: 26px; background: transparent;")
        b_txt = QLabel("Treasury & Cash Management")
        b_txt.setAlignment(Qt.AlignCenter)
        b_txt.setStyleSheet("font-size: 12px; font-weight: 800; color: #1E3A8A; background: transparent;")
        b_layout.addWidget(b_icon)
        b_layout.addWidget(b_txt)

        header_layout.addLayout(header_info, stretch=1)
        header_layout.addWidget(left_banner)
        layout.addWidget(header_container)

        # ==================== شاخص‌های آماری بالا (۵ ستون) ====================
        top_kpi_layout = QHBoxLayout()
        top_kpi_layout.setDirection(QHBoxLayout.RightToLeft)
        top_kpi_layout.setSpacing(12)

        kpis = [
            ("تاریخ و ساعت سیستم", "۱۴۰۴/۰۴/۲۰", "10:35:42", "📅", False),
            ("موجودی کل خزانه (ارز + ریال)", "145,780,650,000", "ریال", "🪙", False),
            ("موجودی ارزی کل", "3,852,430", "USD", "💲", False),
            ("موجودی ریالی کل", "98,450,220,000", "ریال", "📊", False),
            ("پیش‌بینی نقدینگی ۷ روز آینده", "132,580,000,000", "ریال", "📈", True),
        ]

        for title, val, unit, icon, green in kpis:
            card = TopKpiCard(title, val, unit, icon, is_green=green)
            top_kpi_layout.addWidget(card, stretch=1)

        layout.addLayout(top_kpi_layout)

        # ==================== شبکه کارت‌های عملیاتی (۱۰ کارت در ۲ ردیف ۵ تایی) ====================
        grid_layout = QGridLayout()
        grid_layout.setSpacing(14)

        operations = [
            # ردیف ۱ (ستون ۰ تا ۴ از راست به چپ)
            {"r": 0, "c": 0, "code": "01", "title": "ثبت دریافت نقدی", "desc": "ثبت دریافت نقدی ریالی و ارزی به همراه مشخصات کامل منبع", "action": "ثبت جدید", "icon": "📥"},
            {"r": 0, "c": 1, "code": "02", "title": "ثبت پرداخت نقدی", "desc": "ثبت پرداخت نقدی ریالی و ارزی به همراه مشخصات کامل مقصد", "action": "ثبت جدید", "icon": "📤"},
            {"r": 0, "c": 2, "code": "03", "title": "حساب‌های بانکی", "desc": "مدیریت حساب‌های بانکی ریالی و ارزی و مشاهده گردش حساب", "action": "مشاهده حساب‌ها", "icon": "🏛️"},
            {"r": 0, "c": 3, "code": "04", "title": "صندوق‌های نقدی", "desc": "مدیریت صندوق‌های ریالی و ارزی و کنترل موجودی", "action": "مشاهده صندوق‌ها", "icon": "🔒"},
            {"r": 0, "c": 4, "code": "05", "title": "انتقالات بین حساب‌ها", "desc": "انتقال وجه بین صندوق‌ها و حساب‌های بانکی", "action": "انتقال جدید", "icon": "🔁"},

            # ردیف ۲ (ستون ۰ تا ۴ از راست به چپ)
            {"r": 1, "c": 0, "code": "06", "title": "چک‌ها و اسناد دریافتی", "desc": "مدیریت چک‌های دریافتی و پیگیری وضعیت وصول", "action": "مشاهده چک‌ها", "icon": "🧾"},
            {"r": 1, "c": 1, "code": "07", "title": "نرخ ارز و تبدیل", "desc": "نرخ ارز روز و تبدیل بین ارزها و محاسبه معادل ریالی", "action": "مشاهده نرخ‌ها", "icon": "💱"},
            {"r": 1, "c": 2, "code": "08", "title": "تطبیق و مغایرت بانکی", "desc": "تطبیق گردش حساب بانکی با اسناد و دریافت‌ها و پرداخت‌ها", "action": "تطبیق جدید", "icon": "📑"},
            {"r": 1, "c": 3, "code": "09", "title": "پیش‌بینی وجوه نقد", "desc": "پیش‌بینی جریان وجوه نقد و نقدینگی آتی", "action": "مشاهده پیش‌بینی", "icon": "📈"},
            {"r": 1, "c": 4, "code": "10", "title": "گزارش‌های خزانه‌داری", "desc": "گزارش جریان نقدی، مانده‌ها، گردش‌ها و تحلیل نقدینگی", "action": "مشاهده گزارش‌ها", "icon": "📊"},
        ]

        for op in operations:
            card = TreasuryOperationCard(
                code=op["code"],
                title=op["title"],
                description=op["desc"],
                action_text=op["action"],
                icon_symbol=op["icon"]
            )
            grid_layout.addWidget(card, op["r"], op["c"])

        layout.addLayout(grid_layout)

        # ==================== کارت‌های خلاصه پایین (۶ کارت) ====================
        bottom_summary_layout = QHBoxLayout()
        bottom_summary_layout.setDirection(QHBoxLayout.RightToLeft)
        bottom_summary_layout.setSpacing(12)

        summaries = [
            ("خلاصه امروز", "۱۴۰۴/۰۴/۲۰", "", "📅", False, True),
            ("دریافت نقدی", "12,850,000,000", "78,500", "🔄", False, False),
            ("پرداخت نقدی", "8,670,000,000", "45,300", "⛔", True, False),
            ("انتقالات", "5,200,000,000", "12,000", "↔️", False, False),
            ("مانده ابتدای روز", "135,600,250,000", "3,830,230", "🔒", False, False),
            ("مانده پایان روز", "145,780,650,000", "3,852,430", "🛡️", False, False),
        ]

        for title, rial, usd, icn, is_red, is_today in summaries:
            card = BottomSummaryCard(title, rial, usd, icn, is_red=is_red, is_today=is_today)
            bottom_summary_layout.addWidget(card, stretch=1)

        layout.addLayout(bottom_summary_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# نام مستعار برای سازگاری در ساختار پکیج
TreasuryDashboardView = DG11TreasuryView
