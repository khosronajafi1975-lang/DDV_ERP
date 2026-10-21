# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG08: Customs & Clearance Dashboard View
طراحی کاملاً مطابق تصویر اصلی DG-08 با رعایت دقیق چیدمان راست‌چین (RTL)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QGridLayout, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen


class ModernChevronLeft(QWidget):
    """فلش ناوبری باریک سمت چپ کارت‌ها مطابق تصویر"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(14, 18)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#2563EB"), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        # رسم فلش <
        painter.drawLine(10, 3, 3, 9)
        painter.drawLine(3, 9, 10, 15)


class CustomsSubmoduleCard(QFrame):
    """
    کارت زیرمجموعه گمرک با ساختار کاملاً راست‌چین:
    [بج شماره (مثل 01)] + [عنوان و توضیحات + لینک عملیاتی] + [آیکون خطی] + [فلش <]
    """
    def __init__(self, code: str, title: str, description: str, action_text: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setObjectName("customsCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(120)

        # سایه نرم و استاندارد کارت‌ها
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(15, 23, 42, 8))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(14)

        # ۱. بخش سمت راست: بج شماره کارت (مثلا 01)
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

        # ۲. بخش متن‌ها (عنوان، توضیحات و لینک عملیاتی تراز به راست)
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
            lbl_action = QLabel(f"+ {action_text}")
            lbl_action.setAlignment(Qt.AlignRight)
            lbl_action.setStyleSheet("font-size: 11px; font-weight: 700; color: #2563EB; margin-top: 2px;")
            text_layout.addWidget(lbl_action)

        # ۳. بخش آیکون خطی آبی
        icon_label = QLabel(icon_symbol)
        icon_label.setFixedSize(42, 42)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("""
            font-size: 24px;
            color: #2563EB;
            background-color: transparent;
        """)

        # ۴. فلش ناوبری سمت چپ
        arrow_widget = ModernChevronLeft(self)

        # چیدمان نهایی درون کارت از راست به چپ
        layout.addWidget(code_label)
        layout.addLayout(text_layout, stretch=1)
        layout.addWidget(icon_label)
        layout.addWidget(arrow_widget)

        self.setStyleSheet("""
            #customsCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            #customsCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class PerformanceMetricBox(QFrame):
    """کارت‌های بخش خلاصه عملکرد در انتهای صفحه"""
    def __init__(self, value_str: str, label_str: str, icon_symbol: str = "", is_special: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("metricBox")
        self.setFixedHeight(75)

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        # مقدار عددی یا متنی
        val_label = QLabel(value_str)
        val_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        val_label.setStyleSheet(
            "font-size: 16px; font-weight: 800; color: #DC2626;" if is_special else 
            "font-size: 17px; font-weight: 800; color: #059669;" if "%" in value_str or "M" in value_str else 
            "font-size: 17px; font-weight: 800; color: #0F172A;"
        )

        # عنوان شاخص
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

        layout.addLayout(title_vbox, stretch=1)
        layout.addWidget(val_label)

        self.setStyleSheet("""
            #metricBox {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)


class DG08CustomsClearanceView(QWidget):
    """ویوی داشبورد مدیریت گمرک و ترخیص (DG-08)"""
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
        layout.setContentsMargins(32, 24, 32, 32)
        layout.setSpacing(20)

        # ==================== هدر بالای صفحه ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.RightToLeft)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(24)

        # اطلاعات هدر (سمت راست)
        info_vbox = QVBoxLayout()
        info_vbox.setSpacing(8)
        info_vbox.setAlignment(Qt.AlignRight)

        title_row = QHBoxLayout()
        title_row.setDirection(QHBoxLayout.RightToLeft)
        title_row.setSpacing(12)
        title_row.setAlignment(Qt.AlignRight)

        module_icon = QLabel("سومین") # آیکون مامور گمرک
        module_icon.setText("🛃")
        module_icon.setFixedSize(52, 52)
        module_icon.setAlignment(Qt.AlignCenter)
        module_icon.setStyleSheet("""
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 12px;
            font-size: 26px;
        """)

        lbl_title = QLabel("مدیریت گمرک و ترخیص - DG08  ‹")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        title_row.addWidget(module_icon)
        title_row.addWidget(lbl_title)
        title_row.addStretch()

        lbl_breadcrumb = QLabel("🏠 داشبورد  ‹  مدیریت گمرک و ترخیص - DG08")
        lbl_breadcrumb.setAlignment(Qt.AlignRight)
        lbl_breadcrumb.setStyleSheet("font-size: 12px; color: #64748B;")

        # باکس توضیحات
        desc_box = QWidget()
        desc_layout = QHBoxLayout(desc_box)
        desc_layout.setDirection(QHBoxLayout.RightToLeft)
        desc_layout.setContentsMargins(0, 4, 0, 0)
        desc_layout.setSpacing(8)

        info_icon = QLabel("ℹ")
        info_icon.setFixedSize(20, 20)
        info_icon.setAlignment(Qt.AlignCenter)
        info_icon.setStyleSheet("background-color: #2563EB; color: #FFFFFF; border-radius: 10px; font-weight: bold;")

        lbl_desc = QLabel("این بخش شامل ثبت اظهارنامه‌های گمرکی، مدیریت پرونده‌ها، ترانزیت، مجوزها، محاسبه حقوق و عوارض و پیگیری وضعیت ترخیص می‌باشد.")
        lbl_desc.setAlignment(Qt.AlignRight)
        lbl_desc.setStyleSheet("font-size: 13px; color: #475569;")
        lbl_desc.setWordWrap(True)

        desc_layout.addWidget(info_icon)
        desc_layout.addWidget(lbl_desc, stretch=1)

        info_vbox.addLayout(title_row)
        info_vbox.addWidget(lbl_breadcrumb)
        info_vbox.addWidget(desc_box)

        # بنر گرافیکی گمرک (سمت چپ)
        banner_frame = QFrame()
        banner_frame.setFixedSize(260, 110)
        banner_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #DBEAFE, stop:1 #BFDBFE);
            border: 1px solid #93C5FD;
            border-radius: 14px;
        """)
        banner_layout = QVBoxLayout(banner_frame)
        banner_layout.setAlignment(Qt.AlignCenter)
        banner_icons = QLabel("🛃 🚚 📋")
        banner_icons.setAlignment(Qt.AlignCenter)
        banner_icons.setStyleSheet("font-size: 24px; background: transparent;")
        banner_text = QLabel("سامانه جامع امور گمرکی و ترخیص کالا")
        banner_text.setAlignment(Qt.AlignCenter)
        banner_text.setStyleSheet("font-size: 11px; font-weight: bold; color: #1E40AF; background: transparent;")
        banner_layout.addWidget(banner_icons)
        banner_layout.addWidget(banner_text)

        header_layout.addLayout(info_vbox, stretch=1)
        header_layout.addWidget(banner_frame)

        layout.addWidget(header_container)

        # ==================== عنوان زیرمجموعه‌ها ====================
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

        # ماتریس داده‌های کارت‌های DG-08 (از 01 تا 09)
        # col 0 = ستون راست، col 1 = ستون وسط، col 2 = ستون چپ
        cards_data = [
            # سطر 1
            {"row": 0, "col": 0, "code": "01", "title": "ثبت اظهار گمرکی", "desc": "ثبت و ایجاد اظهارنامه‌های صادرات، واردات، ترانزیت و سریال", "action": "ثبت جدید", "icon": "📄"},
            {"row": 0, "col": 1, "code": "02", "title": "مدیریت پرونده‌های گمرکی", "desc": "مشاهده، ویرایش و مدیریت تمامی پرونده‌های گمرکی", "action": "مشاهده پرونده‌ها", "icon": "📁"},
            {"row": 0, "col": 2, "code": "03", "title": "ترانزیت و TIR", "desc": "مدیریت اظهارنامه‌های ترانزیتی (داخلی و خارجی) و کارنه تیر", "action": "مدیریت ترانزیت", "icon": "🚚"},

            # سطر 2
            {"row": 1, "col": 0, "code": "04", "title": "ترخیص قطعی", "desc": "مدیریت مراحل ترخیص قطعی و صدور پروانه گمرکی", "action": "ثبت ترخیص", "icon": "📦"},
            {"row": 1, "col": 1, "code": "05", "title": "مجوزها و کنترل اسناد", "desc": "مدیریت مجوزهای لازم و کنترل اسناد مورد نیاز گمرک", "action": "مدیریت مجوزها", "icon": "📋"},
            {"row": 1, "col": 2, "code": "06", "title": "محاسبه حقوق و عوارض", "desc": "محاسبه حقوق ورودی، عوارض، مالیات، ارزش افزوده و سایر هزینه‌ها", "action": "محاسبه جدید", "icon": "🧮"},

            # سطر 3
            {"row": 2, "col": 0, "code": "07", "title": "رهگیری وضعیت گمرک", "desc": "پیگیری وضعیت اظهارنامه‌ها در گمرک مبدا و مقصد", "action": "رهگیری", "icon": "📍"},
            {"row": 2, "col": 1, "code": "08", "title": "گزارش‌های گمرکی", "desc": "گزارشات آماری و تحلیلی از پرونده‌ها، ترخیص‌ها و هزینه‌های گمرکی", "action": "مشاهده گزارش‌ها", "icon": "📊"},
            {"row": 2, "col": 2, "code": "09", "title": "داشبورد گمرک و ترخیص", "desc": "نمایی کلی عملکرد، KPIها و آمار کلیدی گمرک و ترخیص", "action": "مشاهده داشبورد", "icon": "📈"},
        ]

        for item in cards_data:
            card = CustomsSubmoduleCard(
                code=item["code"],
                title=item["title"],
                description=item["desc"],
                action_text=item["action"],
                icon_symbol=item["icon"]
            )
            grid_layout.addWidget(card, item["row"], item["col"])

        layout.addLayout(grid_layout)

        # ==================== بخش خلاصه عملکرد (پایین صفحه) ====================
        metrics_container = QWidget()
        metrics_layout = QHBoxLayout(metrics_container)
        metrics_layout.setDirection(QHBoxLayout.RightToLeft)
        metrics_layout.setContentsMargins(0, 10, 0, 0)
        metrics_layout.setSpacing(12)

        # عنوان خلاصه عملکرد در سمت راست
        title_metric_box = QFrame()
        title_metric_box.setFixedHeight(75)
        title_metric_layout = QHBoxLayout(title_metric_box)
        title_metric_layout.setDirection(QHBoxLayout.RightToLeft)
        title_metric_layout.setContentsMargins(12, 8, 12, 8)
        
        lbl_mc_title = QLabel("خلاصه عملکرد\nروز اخیر")
        lbl_mc_title.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl_mc_title.setStyleSheet("font-size: 13px; font-weight: 800; color: #0F172A;")
        
        icon_cal = QLabel("📅")
        icon_cal.setStyleSheet("font-size: 18px;")
        
        title_metric_layout.addWidget(lbl_mc_title, stretch=1)
        title_metric_layout.addWidget(icon_cal)
        title_metric_box.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px;")

        metrics_layout.addWidget(title_metric_box, stretch=1)

        # اضافه کردن کارت‌های شاخص عملکردی (به ترتیب از راست به چپ مطابقت تصویر)
        metrics_data = [
            ("28", "اظهارنامه ثبت شده", "📄"),
            ("19", "پرونده در جریان", "📁"),
            ("12", "ترخیص قطعی شده", "✅"),
            ("7", "در انتظار مجوز", "⏳"),
            ("4", "ریجکت / نیاز به اصلاح", "❌"),
            ("12.45M", "جمع حقوق و عوارض (ریال)", "💵"),
        ]

        for val, lbl, icn in metrics_data:
            is_special = (val == "4")
            box = PerformanceMetricBox(val, lbl, icn, is_special=is_special)
            metrics_layout.addWidget(box, stretch=1)

        layout.addWidget(metrics_container)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# نام‌های استاندارد برای یکپارچه‌سازی در ماژول‌های پروژه
CustomsClearanceView = DG08CustomsClearanceView
DG08DashboardView = DG08CustomsClearanceView
CustomsView = DG08CustomsClearanceView
