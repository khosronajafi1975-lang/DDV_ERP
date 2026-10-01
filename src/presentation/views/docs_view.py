from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class DocsView(QWidget):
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

        title = QLabel("مدیریت اسناد و بایگانی الکترونیک - DG09")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("کل اسناد آرشیو", "4,850 سند"),
            ("بارنامه‌ها و CMR", "2,310 فقره"),
            ("اسناد نیازمند تایید", "34 مورد"),
            ("انقضای مدارک تجاری", "12 فقره")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #dc2626;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["شناسه سند", "نوع سند", "شماره پرونده مرتبط", "فرمت/سایز", "تاریخ بارگذاری"])
        items = [
            ("DOC-7041", "بارنامه دریایی (B/L)", "SH-1404-098", "PDF (1.8 MB)", "1404/04/18"),
            ("DOC-7042", "گواهی مبدا (COO)", "SH-1404-102", "PDF (850 KB)", "1404/04/19"),
            ("DOC-7043", "لیست عدلبندی (Packing List)", "SH-1404-105", "XLSX (420 KB)", "1404/04/19"),
            ("DOC-7044", "بیمه‌نامه ترانزیت", "SH-1404-110", "PDF (2.1 MB)", "1404/04/20"),
            ("DOC-7045", "اظهارنامه خروج", "SH-1404-114", "PDF (980 KB)", "1404/04/20")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["بارگذاری سند جدید", "بایگانی پرونده", "تولید گزارش CMR", "جستجوی پیشرفته اسناد"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #dc2626; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)