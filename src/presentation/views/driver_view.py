from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class DriverView(QWidget):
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

        title = QLabel("مدیریت رانندگان - DG07")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("کل رانندگان ثبت‌شده", "185 نفر"),
            ("رانندگان در سفر", "94 نفر"),
            ("آماده تخصیص ماموریت", "68 نفر"),
            ("نیاز به تمدید مدارک", "23 نفر")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #d97706;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["کد پرسنلی", "نام و نام خانوادگی", "پایه گواهینامه", "کارت هوشمند", "وضعیت"])
        items = [
            ("DRV-201", "حسین مرادی", "پایه یکم", "فعال (تا 1405/01)", "در سفر"),
            ("DRV-202", "رضا صادقی", "پایه یکم ترانزیت", "فعال (تا 1404/10)", "آماده ماموریت"),
            ("DRV-203", "مسعود کمالی", "پایه دوم", "نیاز به تمدید", "استراحت"),
            ("DRV-204", "مهدی اکبری", "پایه یکم ترانزیت", "فعال (تا 1404/12)", "در سفر"),
            ("DRV-205", "امیرحسین رضایی", "پایه یکم", "فعال (تا 1405/03)", "آماده ماموریت")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ثبت راننده جدید", "بررسی کارت سلامت", "محاسبه کارکرد و حق‌الزحمه", "تخصیص راننده به ناوگان"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #d97706; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)