from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class ReportsView(QWidget):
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

        title = QLabel("مرکز گزارش‌ها و صورت‌های مدیریتی - DG13")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("گزارش‌های زمان‌بندی‌شده", "16 قالب فعال"),
            ("خروجی‌های تولیدشده امروز", "84 گزارش"),
            ("گزارش‌های دوره‌ای معوق", "0 مورد"),
            ("فرمت‌های خروجی فعال", "PDF / Excel / CSV")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #0d9488;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["عنوان گزارش", "ماژول مرجع", "دوره زمانی", "آخرین زمان اجرا", "تولیدکننده"])
        items = [
            ("گزارش جامع تناژ ترانزیت ماهیانه", "عملیات و باربری", "ماهیانه", "1404/04/22 08:30", "سیستم (اتوماتیک)"),
            ("بیلان مالی و سودآوری پروژه‌ها", "حسابداری", "فصلی", "1404/04/21 16:45", "مدیر مالی"),
            ("راندمان و مصرف سوخت ناوگان", "ناوگان و خودروها", "هفتگی", "1404/04/20 12:10", "سرپرست ترابری"),
            ("تراز معوقات مشتریان بدهکار", "خزانه‌داری", "روزانه", "1404/04/22 09:00", "سیستم (اتوماتیک)"),
            ("وضعیت کوتاژها و تاخیرات گمرکی", "گمرک و ترخیص", "ماهیانه", "1404/04/18 14:20", "کارشناس گمرک")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["طراحی گزارش پویا", "دریافت خروجی اکسل", "چاپ گزارش PDF", "زمان‌بندی ارسال خودکار"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #0d9488; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)