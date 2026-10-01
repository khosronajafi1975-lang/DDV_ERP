from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class TrackingView(QWidget):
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

        title = QLabel("رهگیری زنده و مانیتورینگ محموله‌ها - DG15")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("محموله‌های برخط در جاده", "78 ناوگان"),
            ("محموله‌های توقف غیرمجاز", "2 مورد"),
            ("ورود به گمرکات مرزی", "14 کانتینر"),
            ("تحویل موفق 24 ساعت گذشته", "32 پرونده")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #ea580c;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["شناسه ردیابی", "شماره بارنامه", "ناوگان و راننده", "موقعیت GPS زنده", "تخمین زمان رسیدن (ETA)"])
        items = [
            ("TRK-9901", "BL-1404-551", "ولوو 88ع345 - مرادی", "کیلومتر 45 اتوبان قم-کاشان", "3 ساعت آینده"),
            ("TRK-9902", "BL-1404-558", "اسکانیا 66ج77 - اکبری", "ورودی گمرک سهلان", "رسیده به مقصد"),
            ("TRK-9903", "BL-1404-560", "رنو 44ق99 - رضایی", "محور سیرجان-بندرعباس", "6 ساعت آینده"),
            ("TRK-9904", "BL-1404-569", "ایسوزو 72ب33 - صادقی", "محدوده غرب تهران", "1 ساعت آینده"),
            ("TRK-9905", "BL-1404-572", "کفی 99د21 - اسدی", "توقف در تیرپارک سلفچگان", "توقف مجاز استراحت")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["نمایش نقشه ماهواره‌ای", "ارسال لینک ردیابی به مشتری", "تعریف ژئوفنس (Geofence)", "گزارش سرعت و توقفات"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #ea580c; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)