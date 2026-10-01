from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class CustomsView(QWidget):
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

        title = QLabel("مدیریت امور گمرکی و ترخیص - DG08")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("اظهارنامه‌های فعال", "42 فقره"),
            ("در انتظار ارزیابی", "18 فقره"),
            ("ترخیص‌شده ماه جاری", "95 فقره"),
            ("توقیف یا مغایرت", "3 مورد")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #7c3aed;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["شماره کوتاژ", "نام گمرک", "نوع تشریفات", "مسیر ارزیابی", "وضعیت"])
        items = [
            ("COT-893201", "گمرک شهید رجایی", "واردات قطعی", "مسیر زرد", "بررسی اسنادی"),
            ("COT-893202", "گمرک بازرگان", "ترانزیت خارجی", "مسیر سبز", "صدور پروانه"),
            ("COT-893203", "گمرک فرودگاه امام", "واردات تجاری", "مسیر قرمز", "ارزیابی فیزیکی"),
            ("COT-893204", "گمرک بوشهر", "صادرات", "مسیر سبز", "ترخیص نهایی"),
            ("COT-893205", "گمرک سرخس", "ترانزیت ریلی", "مسیر زرد", "در انتظار تایید آزمایشگاه")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ثبت کوتاژ جدید", "استعلام سامانه EPL", "محاسبه حقوق و عوارض", "ثبت مجوزهای ترخیص"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #7c3aed; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)