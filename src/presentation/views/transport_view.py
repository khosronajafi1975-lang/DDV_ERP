from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QScrollArea, QGridLayout
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QCursor

class TransportSubmoduleCard(QFrame):
    """کارت‌های زیرمجموعه ماژول حمل و نقل با قابلیت تعاملی (Hover)"""
    def __init__(self, code_num: str, title: str, description: str, icon_symbol: str = "🚚", parent=None):
        super().__init__(parent)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            QFrame:hover {
                border: 1.5px solid #0284C7;
                background-color: #F8FAFC;
            }
            QLabel {
                background-color: transparent;
                border: none;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)

        # دکمه فلش جهت ناوبری
        arrow_lbl = QLabel("‹")
        arrow_lbl.setStyleSheet("color: #0284C7; font-size: 20px; font-weight: bold;")
        layout.addWidget(arrow_lbl)

        # بخش متنی (عنوان و توضیحات)
        text_container = QVBoxLayout()
        text_container.setSpacing(4)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #0F172A; font-size: 13px; font-weight: bold;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        
        desc_lbl = QLabel(description)
        desc_lbl.setStyleSheet("color: #64748B; font-size: 11px;")
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        desc_lbl.setWordWrap(True)

        text_container.addWidget(title_lbl)
        text_container.addWidget(desc_lbl)
        layout.addLayout(text_container, stretch=1)

        # آیکون وسط کارت
        icon_lbl = QLabel(icon_symbol)
        icon_lbl.setStyleSheet("font-size: 20px; color: #0284C7;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_lbl)

        # شماره کارت (گوشه بالا)
        num_container = QVBoxLayout()
        num_lbl = QLabel(code_num)
        num_lbl.setStyleSheet("color: #0284C7; font-size: 11px; font-weight: bold; background-color: #E0F2FE; border-radius: 4px; padding: 2px 5px;")
        num_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        num_container.addWidget(num_lbl)
        num_container.addStretch()
        layout.addLayout(num_container)


class TransportView(QWidget):
    """صفحه جامع مدیریت حمل و نقل - DG04"""
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: #F8FAFC; }")

        container = QWidget()
        container.setStyleSheet("background-color: #F8FAFC;")
        content_layout = QVBoxLayout(container)
        content_layout.setContentsMargins(24, 20, 24, 24)
        content_layout.setSpacing(20)

        # ۱. هدر بالای صفحه و بنر راهنما
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #FFFFFF; border-radius: 12px; border: 1px solid #E2E8F0;")
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(20, 16, 20, 16)
        header_layout.setSpacing(8)

        title_row = QHBoxLayout()
        
        # تگ آیکون
        icon_box = QLabel("🚚")
        icon_box.setStyleSheet("font-size: 28px; background-color: #E0F2FE; border-radius: 8px; padding: 6px;")
        
        title_meta = QVBoxLayout()
        title_lbl = QLabel("مدیریت حمل و نقل - DG04")
        title_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #0F172A; border: none;")
        
        breadcrumb = QLabel("داشبورد  ›  مدیریت حمل و نقل - DG04")
        breadcrumb.setStyleSheet("color: #64748B; font-size: 12px; border: none;")
        
        title_meta.addWidget(title_lbl)
        title_meta.addWidget(breadcrumb)
        
        title_row.addWidget(icon_box)
        title_row.addLayout(title_meta)
        title_row.addStretch()
        header_layout.addLayout(title_row)

        # توضیحات بنر
        info_frame = QFrame()
        info_frame.setStyleSheet("background-color: #EFF6FF; border-radius: 8px; border: 1px solid #BFDBFE;")
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(12, 8, 12, 8)
        
        info_icon = QLabel("ℹ")
        info_icon.setStyleSheet("color: #1D4ED8; font-size: 14px; font-weight: bold; border: none;")
        info_text = QLabel("این بخش شامل مدیریت جامع فرآیندهای حمل و نقل در تمامی مدها (زمینی، دریایی، هوایی، ریلی و لنجی)، برنامه‌ریزی، رزرو، رهگیری، اسناد و گزارشات مربوطه می‌باشد.")
        info_text.setStyleSheet("color: #1E40AF; font-size: 12px; border: none;")
        info_text.setWordWrap(True)
        
        info_layout.addWidget(info_icon)
        info_layout.addWidget(info_text, stretch=1)
        header_layout.addWidget(info_frame)

        content_layout.addWidget(header_frame)

        # ۲. عنوان بخش کارت‌ها
        section_lbl = QLabel("زیر مجموعه‌ها")
        section_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #0284C7; margin-top: 4px;")
        content_layout.addWidget(section_lbl)

        # ۳. ماتریس ۱۵ زیرمجموعه مطابق تصویر مرجع
        grid = QGridLayout()
        grid.setSpacing(14)

        # داده‌های ۱۵ گانه مطابق DG-04
        items = [
            ("01", "ثبت حمل جدید", "ثبت اطلاعات حمل و ایجاد پرونده حمل جدید", "➕"),
            ("02", "برنامه حمل", "برنامه‌ریزی و زمان‌بندی حمل و نقل", "📅"),
            ("03", "حمل‌های فعال", "مدیریت و پیگیری حمل‌های در حال انجام", "🚚"),
            ("04", "حمل دریایی", "مدیریت حمل و نقل دریایی و خطوط کشتیرانی", "🚢"),
            ("05", "حمل ریلی", "مدیریت حمل و نقل ریلی و واگن‌ها", "🚆"),
            ("06", "حمل ترکیبی", "مدیریت حمل‌های ترکیبی و چند وجهی", "🔗"),
            ("07", "حمل زمینی", "مدیریت حمل و نقل جاده‌ای، کامیون و ناوگان زمینی", "🚛"),
            ("08", "رزرو ظرفیت", "رزرو فضا و ظرفیت از شرکت‌های حمل و خطوط", "🔖"),
            ("09", "حمل لنجی (باری)", "مدیریت حمل و نقل لنجی و شناورهای باری", "⛵"),
            ("10", "عملیات حمل", "مدیریت عملیات بارگیری، تخلیه، ترانزیت و تحویل", "🚜"),
            ("11", "اسناد حمل و بارنامه", "صدور و مدیریت اسناد حمل، بارنامه و نامه‌های بار", "📄"),
            ("12", "مسیرها و شبکه حمل", "مدیریت مسیرها، نقاط توقف و شبکه حمل", "📍"),
            ("13", "تنظیمات حمل و نقل", "تنظیمات انواع حمل، تعرفه‌ها، قالب‌ها و پارامترهای سیستم", "⚙️"),
            ("14", "داشبورد حمل و نقل", "نمای کلی شاخص‌ها و وضعیت حمل و نقل", "📊"),
            ("15", "گزارش‌ها و تحلیل حمل", "گزارشات عملیاتی، هزینه‌ای و تحلیلی حمل و نقل", "📈"),
        ]

        # چیدمان ۳ ستونه از راست به چپ
        for idx, (code_num, title, desc, icon) in enumerate(items):
            card = TransportSubmoduleCard(code_num, title, desc, icon)
            row = idx // 3
            col = idx % 3
            grid.addWidget(card, row, col)

        content_layout.addLayout(grid)
        content_layout.addStretch()

        scroll_area.setWidget(container)
        main_layout.addWidget(scroll_area)