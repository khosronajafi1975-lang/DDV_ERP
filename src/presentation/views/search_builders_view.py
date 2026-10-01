from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class SearchBuildersView(QWidget):
    def __init__(self, db_manager=None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self._build_ui()

    def _build_ui(self) -> None:
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        wrap = QWidget()
        wrap.setStyleSheet("background: #f8fafc;")
        main = QVBoxLayout(wrap)
        main.setContentsMargins(20, 20, 20, 20)
        main.setSpacing(16)

        title = QLabel("موتور جستجوی پیشرفته و فیلترساز سازمانی - DG17")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("فیلترهای ذخیره‌شده کاربران", "38 الگو"),
            ("جستجوهای ایندکس‌شده سیستم", "145,000 رکورد"),
            ("میانگین سرعت پاسخ کوئری", "18 میلی‌ثانیه"),
            ("کوئری‌های پرکاربرد ماه", "1,240 کوئری")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #475569;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["عنوان جستجو / فیلتر", "بخش مرتبط", "شرایط کلیدی", "دسترسی", "آخرین استفاده"])
        items = [
            ("بارهای ترانزیتی معوق بیش از ۳ روز", "عملیات", "وضعیت: ترانزیت + تاخیر > 72h", "مدیران عملیات", "امروز 10:15"),
            ("فاکتورهای ارزی تسویه‌نشده بالای 10K$", "مالی و ارز", "واحد: USD + مبلغ > 10,000", "حسابداری", "دیروز 17:30"),
            ("ناوگان آماده بارگیری در هاب جنوب", "ناوگان", "موقعیت: هاب بندر + وضعیت: آماده", "ترابری", "امروز 11:00"),
            ("مشتریان VIP با اعتبار منفی", "CRM", "سطح: طلایی + بدهی > سقف مجاز", "فروش و مالی", "1404/04/20"),
            ("اسناد گمرکی نیازمند مجوز استاندارد", "گمرک", "نوع مجوز: استاندارد + وضعیت: معلق", "امور گمرک", "1404/04/19")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["اجرای جستجوی سفارشی", "ذخیره فیلتر فعلی", "تنظیمات ایندکس پایگاه‌داده", "خروجی هوشمند داده"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #475569; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)