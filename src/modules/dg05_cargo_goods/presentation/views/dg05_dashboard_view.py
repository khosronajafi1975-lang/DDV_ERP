# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG05: Cargo & Goods Management Dashboard View
منطبق دقیق با طرح مدیریت کالا DG-05
کاملاً راست‌به‌چپ (RTL)، ساختار گرید ۳ ستونه و کارت‌های تعاملی
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class GoodsSubmoduleCard(QFrame):
    """
    کارت زیرمجموعه مدیریت کالا
    ترتیب چیدمان از راست به چپ:
    [کد عددی 01] -> [آیکون خطی آبی] -> [عنوان و توضیحات متنی] -> [فلش ناوبری < در چپ]
    """
    def __init__(self, code: str, title: str, description: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("goodsCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(105)
        self.setLayoutDirection(Qt.RightToLeft)

        # سایه ملایم و سبک مطابق طراحی
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(15, 23, 42, 12))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(14)

        # ۱. نشانگر شماره/کد (سمت راست‌ترین بخش)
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
            font-size: 22px;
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
            #goodsCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #goodsCard:hover {
                border: 1px solid #38BDF8;
                background-color: #F8FAFC;
            }
        """)


class DG05CargoGoodsView(QWidget):
    """ویوی اصلی داشبورد DG-05: مدیریت کالا"""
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

        module_icon = QLabel("📦")
        module_icon.setFixedSize(48, 48)
        module_icon.setAlignment(Qt.AlignCenter)
        module_icon.setStyleSheet("""
            background-color: #F0F9FF;
            border: 1px solid #BAE6FD;
            border-radius: 10px;
            font-size: 26px;
            color: #0284C7;
        """)

        lbl_title = QLabel("›  مدیریت کالا - DG05")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        title_row.addWidget(lbl_title)
        title_row.addWidget(module_icon)

        # مسیر ناوبری (Breadcrumb)
        lbl_breadcrumb = QLabel("🏠 داشبورد  ›  مدیریت کالا - DG05")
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
            "این بخش شامل مدیریت اطلاعات کالاها، گروه‌بندی، مشخصات فنی، کدهای تعرفه، واحدهای اندازه‌گیری، بسته‌بندی‌ها و انبارداری می‌باشد."
        )
        lbl_desc.setStyleSheet("font-size: 13px; color: #475569;")
        lbl_desc.setWordWrap(True)

        desc_layout.addWidget(info_icon)
        desc_layout.addWidget(lbl_desc, stretch=1)

        info_vbox.addLayout(title_row)
        info_vbox.addWidget(lbl_breadcrumb)
        info_vbox.addWidget(desc_box)

        # بنر گرافیکی انبار کالا سمت چپ
        banner_frame = QFrame()
        banner_frame.setFixedSize(240, 115)
        banner_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #E0F2FE, stop:1 #BAE6FD);
            border: 1px solid #7DD3FC;
            border-radius: 14px;
        """)
        banner_layout = QVBoxLayout(banner_frame)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_icon_lbl = QLabel("📦 🚜 🏭 📋")
        banner_icon_lbl.setAlignment(Qt.AlignCenter)
        banner_icon_lbl.setStyleSheet("font-size: 24px; background: transparent;")
        banner_text_lbl = QLabel("انبارداری و مدیریت کالا")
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

        # داده‌های دقیق ۱۵ کارت منطبق بر تصویر:
        # ستون 0: راست | ستون 1: وسط | ستون 2: چپ
        cards_data = [
            # سطر اول
            (0, 0, "01", "لیست کالاها", "مدیریت و مشاهده لیست کالاهای ثبت شده", "📋"),
            (0, 1, "02", "کالاهای جدید", "ثبت اطلاعات کالاهای جدید و مشخصات پایه", "📥"),
            (0, 2, "03", "گروه‌بندی کالاها", "مدیریت دسته‌بندی و گروه‌های کالا و زیرگروه‌ها", "🗂"),

            # سطر دوم
            (1, 0, "04", "واحدهای اندازه‌گیری", "تعریف و مدیریت واحدهای اندازه‌گیری کالا", "⚖"),
            (1, 1, "05", "مشخصات فنی کالا", "مدیریت ویژگی‌ها، مشخصات و اطلاعات فنی کالاها", "📝"),
            (1, 2, "06", "کدهای تعرفه (HS Code)", "مدیریت کدهای HS و تعرفه‌های گمرکی کالاها", "║▌║"),

            # سطر سوم
            (2, 0, "07", "برند و تولیدکننده", "مدیریت برندها، تولیدکنندگان و کشور سازنده", "🏭"),
            (2, 1, "08", "بسته‌بندی کالا", "مدیریت انواع بسته‌بندی، ابعاد و مشخصات بسته‌ها", "📦"),
            (2, 2, "09", "کالاهای خطرناک (DG)", "مدیریت کالاهای خطرناک و کلاس‌های خطر و الزامات حمل", "⚠️"),

            # سطر چهارم
            (3, 0, "10", "موجودی و انبار کالا", "مدیریت موجودی، انبارها و موقعیت کالا", "🏬"),
            (3, 1, "11", "تصاویر و فایل‌های کالا", "مدیریت تصاویر، فایل‌ها و مدارک مرتبط با کالا", "🖼"),
            (3, 2, "12", "مستندات و گواهی‌ها", "مدیریت گواهی‌ها، مجوزها و اسناد مرتبط با کالا", "📜"),

            # سطر پنجم
            (4, 0, "13", "تنظیمات کالا", "تنظیمات عمومی و پارامترهای مدیریت کالا", "⚙"),
            (4, 1, "14", "داشبورد کالا", "نمای کلی وضعیت کالاها و شاخص‌های کلیدی", "📊"),
            (4, 2, "15", "گزارش‌های کالا", "گزارش‌های تحلیلی و آماری در مورد کالاها", "📉"),
        ]

        for row, col, code, title, desc, icon in cards_data:
            card = GoodsSubmoduleCard(code=code, title=title, description=desc, icon_symbol=icon)
            grid_layout.addWidget(card, row, col)

        layout.addLayout(grid_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# شناسه‌های استاندارد رجیستری مرکزی
CargoGoodsView = DG05CargoGoodsView
DG05DashboardView = DG05CargoGoodsView
GoodsView = DG05CargoGoodsView
