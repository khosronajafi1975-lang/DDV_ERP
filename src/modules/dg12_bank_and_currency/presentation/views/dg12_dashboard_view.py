# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG12: Bank & Currency Management Dashboard View
طراحی کاملاً وفادار و منطبق با تصویر مرجع DG-12 (چیدمان راست‌چین RTL)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QGridLayout, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt


class TopKpiStatCard(QFrame):
    """کارت‌های شاخص‌های بالایی (۶ کارت)"""
    def __init__(self, title: str, main_val: str, sub_val: str, icon_symbol: str = "", is_green: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("kpiStatCard")
        self.setFixedHeight(105)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        # متن‌ها و مقادیر (راست‌چین)
        text_vbox = QVBoxLayout()
        text_vbox.setSpacing(4)
        text_vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight)
        lbl_title.setStyleSheet("font-size: 11px; color: #475569; font-weight: 600;")
        text_vbox.addWidget(lbl_title)

        val_color = "#16A34A" if is_green else "#0F172A"
        lbl_val = QLabel(main_val)
        lbl_val.setAlignment(Qt.AlignRight)
        lbl_val.setStyleSheet(f"font-size: 16px; font-weight: 800; color: {val_color};")
        text_vbox.addWidget(lbl_val)

        if sub_val:
            lbl_sub = QLabel(sub_val)
            lbl_sub.setAlignment(Qt.AlignRight)
            lbl_sub.setStyleSheet("font-size: 11px; color: #64748B; font-weight: 600;")
            text_vbox.addWidget(lbl_sub)

        layout.addLayout(text_vbox, stretch=1)

        # آیکون سمت چپ (در صورت وجود)
        if icon_symbol:
            lbl_icon = QLabel(icon_symbol)
            lbl_icon.setFixedSize(40, 40)
            lbl_icon.setAlignment(Qt.AlignCenter)
            lbl_icon.setStyleSheet("""
                background-color: #F8FAFC;
                color: #2563EB;
                font-size: 20px;
                border-radius: 8px;
                border: 1px solid #E2E8F0;
            """)
            layout.addWidget(lbl_icon)

        self.setStyleSheet("""
            #kpiStatCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)


class BankOperationCard(QFrame):
    """
    کارت عملیاتی مدیریت بانک و ارز:
    شامل بج شماره، عنوان، متن توضیحات، آیکون خطی آبی و دکمه لینک اقدام در پایین
    """
    def __init__(self, code: str, title: str, description: str, action_text: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("bankOpCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(180)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # ردیف هدر: کد در گوشه راست یا چپ و عنوان
        header_layout = QHBoxLayout()
        header_layout.setDirection(QHBoxLayout.RightToLeft)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_title.setStyleSheet("font-size: 14px; font-weight: 800; color: #0F172A;")

        lbl_code = QLabel(code)
        lbl_code.setFixedSize(26, 22)
        lbl_code.setAlignment(Qt.AlignCenter)
        lbl_code.setStyleSheet("""
            background-color: #EFF6FF;
            color: #1D4ED8;
            font-size: 11px;
            font-weight: 800;
            border-radius: 5px;
            border: 1px solid #BFDBFE;
        """)

        header_layout.addWidget(lbl_title, stretch=1)
        header_layout.addWidget(lbl_code)
        layout.addLayout(header_layout)

        # ردیف میانی: توضیحات سمت راست و آیکون سمت چپ
        mid_layout = QHBoxLayout()
        mid_layout.setDirection(QHBoxLayout.RightToLeft)
        mid_layout.setSpacing(12)

        lbl_desc = QLabel(description)
        lbl_desc.setWordWrap(True)
        lbl_desc.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_desc.setStyleSheet("font-size: 11px; color: #64748B; line-height: 1.4;")

        lbl_icon = QLabel(icon_symbol)
        lbl_icon.setFixedSize(46, 46)
        lbl_icon.setAlignment(Qt.AlignCenter)
        lbl_icon.setStyleSheet("""
            background-color: #F8FAFC;
            color: #1D4ED8;
            font-size: 24px;
            border-radius: 8px;
            border: 1px solid #E2E8F0;
        """)

        mid_layout.addWidget(lbl_desc, stretch=1)
        mid_layout.addWidget(lbl_icon)
        layout.addLayout(mid_layout, stretch=1)

        # ردیف پایین: اقدام
        lbl_action = QLabel(f"‹  {action_text}")
        lbl_action.setAlignment(Qt.AlignCenter)
        lbl_action.setStyleSheet("""
            font-size: 12px;
            font-weight: 700;
            color: #2563EB;
            padding-top: 4px;
        """)
        layout.addWidget(lbl_action)

        self.setStyleSheet("""
            #bankOpCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #bankOpCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class DG12BankCurrencyView(QWidget):
    """ویوی کامل داشبورد مدیریت بانک و ارز DG-12"""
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

        # ==================== هدر، عنوان و بنر گرافیکی ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.RightToLeft)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(20)

        # آیکون ساختمان بانک کلاسیک (راست هدر)
        bank_icon_box = QFrame()
        bank_icon_box.setFixedSize(70, 70)
        bank_icon_box.setStyleSheet("""
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
        """)
        bib_layout = QVBoxLayout(bank_icon_box)
        bib_layout.setContentsMargins(0, 0, 0, 0)
        lbl_bank_top = QLabel("🏛️")
        lbl_bank_top.setAlignment(Qt.AlignCenter)
        lbl_bank_top.setStyleSheet("font-size: 34px; color: #1D4ED8;")
        bib_layout.addWidget(lbl_bank_top)
        header_layout.addWidget(bank_icon_box)

        # عناوین وسط هدر
        center_vbox = QVBoxLayout()
        center_vbox.setSpacing(4)
        center_vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel("مدیریت بانک و ارز - DG12")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        lbl_breadcrumb = QLabel("داشبورد   ›   مدیریت بانک و ارز - DG12   🏠")
        lbl_breadcrumb.setStyleSheet("font-size: 11px; color: #64748B; font-weight: 600;")

        center_vbox.addWidget(lbl_title)
        center_vbox.addWidget(lbl_breadcrumb)

        # نوار اعلان آبی اطلاعات
        info_strip = QFrame()
        info_strip.setStyleSheet("""
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 8px;
        """)
        info_strip_layout = QHBoxLayout(info_strip)
        info_strip_layout.setDirection(QHBoxLayout.RightToLeft)
        info_strip_layout.setContentsMargins(12, 6, 12, 6)
        info_strip_layout.setSpacing(8)

        lbl_i = QLabel("ℹ️")
        lbl_i.setStyleSheet("font-size: 14px; background: transparent;")
        lbl_info_text = QLabel("مدیریت کلیه حساب‌های بانکی ریالی و ارزی، نرخ ارز، معاملات ارزی، حوالجات و تطبیق بانک.")
        lbl_info_text.setStyleSheet("font-size: 11px; color: #1E3A8A; font-weight: 600; background: transparent;")

        info_strip_layout.addWidget(lbl_i)
        info_strip_layout.addWidget(lbl_info_text, stretch=1)
        center_vbox.addWidget(info_strip)

        header_layout.addLayout(center_vbox, stretch=1)

        # بنر گرافیکی تصویری سمت چپ هدر
        left_graphic_frame = QFrame()
        left_graphic_frame.setFixedSize(260, 110)
        left_graphic_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #EFF6FF, stop:1 #DBEAFE);
            border: 1px solid #BFDBFE;
            border-radius: 14px;
        """)
        lg_layout = QVBoxLayout(left_graphic_frame)
        lg_layout.setAlignment(Qt.AlignCenter)
        lg_layout.setSpacing(4)
        lg_icons = QLabel("🏛️ 🌐 💳 🪙")
        lg_icons.setAlignment(Qt.AlignCenter)
        lg_icons.setStyleSheet("font-size: 26px; background: transparent;")
        lg_label = QLabel("Bank & Currency Operations")
        lg_label.setAlignment(Qt.AlignCenter)
        lg_label.setStyleSheet("font-size: 11px; font-weight: 800; color: #1E40AF; background: transparent;")
        lg_layout.addWidget(lg_icons)
        lg_layout.addWidget(lg_label)

        header_layout.addWidget(left_graphic_frame)
        layout.addWidget(header_container)

        # ==================== شاخص‌های آماری بالایی (۶ ستون KPI) ====================
        kpi_layout = QHBoxLayout()
        kpi_layout.setDirection(QHBoxLayout.RightToLeft)
        kpi_layout.setSpacing(12)

        kpis = [
            ("تاریخ به‌روزرسانی نرخ ارز", "1404/04/20", "10:15", "📅", False),
            ("آخرین نرخ ارز", "55,230", "تومان", "", False),
            ("موجودی کل ارزی", "3,852,430", "USD", "", True),
            ("موجودی کل ریالی", "98,450,220,000", "ریال", "", True),
            ("حساب‌های ارزی", "16", "حساب", "", False),
            ("تعداد حساب‌های بانکی", "28", "حساب", "", False),
        ]

        for title, main_v, sub_v, icn, is_grn in kpis:
            card = TopKpiStatCard(title, main_v, sub_v, icon_symbol=icn, is_green=is_grn)
            kpi_layout.addWidget(card, stretch=1)

        layout.addLayout(kpi_layout)

        # ==================== شبکه کارت‌های عملیاتی (۲ ردیف ۴ ستونه) ====================
        grid = QGridLayout()
        grid.setSpacing(14)

        # ردیف ۱ (ستون ۰ تا ۳ راست به چپ)
        ops_row1 = [
            (0, 0, "01", "حساب‌های بانکی", "ثبت و مدیریت حساب‌های بانکی ریالی و ارزی", "مدیریت حساب‌ها", "📄"),
            (0, 1, "02", "معاملات ارزی", "ثبت و مدیریت خرید و فروش، تراز و حوالجات", "مشاهده معاملات", "🔄"),
            (0, 2, "03", "نرخ ارز و تبدیل", "ثبت و مدیریت نرخ ارز و تسعیر", "مشاهده نرخ‌ها", "⇄"),
            (0, 3, "04", "تطبیق و مغایرت بانکی", "تطبیق گردش حساب با دفاتر مالی", "مشاهده حساب‌ها", "🏛️"),
        ]

        # ردیف ۲ (ستون ۰ تا ۳ راست به چپ)
        ops_row2 = [
            (1, 0, "08", "تنظیمات بانک و ارز", "تعریف بانک‌ها، شعب، کارمزدها و تنظیمات", "تنظیمات", "⚙️"),
            (1, 1, "07", "چک‌ها و ضمانت‌نامه‌ها", "مدیریت چک‌ها، ضمانت‌نامه‌ها و اعتبارات", "مشاهده چک‌ها", "📑"),
            (1, 2, "06", "گزارش‌های بانکی و ارزی", "گزارش مانده، گردش، تطبیق، معاملات", "مشاهده گزارش‌ها", "📊"),
            (1, 3, "05", "حوالجات ارزی", "ثبت و پیگیری حوالجات وارده و صادره", "مشاهده حوالجات", "💸"),
        ]

        for r, c, code, title, desc, action, icon in ops_row1 + ops_row2:
            card = BankOperationCard(code, title, desc, action, icon)
            grid.addWidget(card, r, c)

        layout.addLayout(grid)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# نام مستعار استاندارد جهت فراخوانی
BankCurrencyDashboardView = DG12BankCurrencyView
