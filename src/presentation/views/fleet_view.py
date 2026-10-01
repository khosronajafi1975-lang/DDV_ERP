from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class FleetView(QWidget):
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

        title = QLabel("مدیریت ناوگان حمل‌ونقل - DG06")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("کل وسایل نقلیه", "148 دستگاه"),
            ("وسایل نقلیه فعال", "112 در ماموریت"),
            ("در دست تعمیر", "14 دستگاه"),
            ("آماده‌به‌کار در پارکینگ", "22 دستگاه")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #0f766e;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["پلاک/شناسه", "نوع خودرو", "مدل و ساخت", "وضعیت معاینه فنی", "موقعیت فعلی"])
        items = [
            ("ایران 88 - 345 ع 12", "کشنده ولوو FH500", "2021", "معتبر (تا 1404/08)", "محور اصفهان-شیراز"),
            ("ایران 72 - 876 ب 33", "کامیونت ایسوزو", "2019", "معتبر (تا 1404/05)", "تخلیه تهران"),
            ("ایران 66 - 542 ج 77", "کشنده اسکانیا R450", "2020", "منقضی شده", "تعمیرگاه مرکزی"),
            ("ایران 99 - 118 د 21", "تریلر کفی 13.60", "2022", "معتبر (تا 1404/11)", "گمرک بندرعباس"),
            ("ایران 44 - 654 ق 99", "کشنده رنو T480", "2021", "معتبر (تا 1404/07)", "بارگیری بازرگان")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ثبت خودرو جدید", "سرویس و نگهداری", "ثبت مدارک و بیمه", "تخصیص بارنامه"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #0f766e; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)