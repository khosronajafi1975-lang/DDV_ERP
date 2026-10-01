from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class TreasuryView(QWidget):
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

        title = QLabel("خزانه‌داری، چک و اسناد دریافتنی/پرداختنی - DG11")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("چک‌های دریافتی نزد صندوق", "2,400,000,000 ریال"),
            ("چک‌های پرداختی سررسید نزدیک", "1,850,000,000 ریال"),
            ("موجودی تنخواه گردان‌ها", "450,000,000 ریال"),
            ("چک‌های در جریان وصول", "18 فقره")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #4338ca;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["شناسه صیادی / چک", "صادرکننده / دریافت‌کننده", "مبلغ (ریال)", "سررسید", "وضعیت چک"])
        items = [
            ("CHK-890124", "شرکت فولاد غرب", "850,000,000", "1404/05/10", "در جریان وصول"),
            ("CHK-890125", "پتروشیمی جم", "1,200,000,000", "1404/05/15", "نزد صندوق"),
            ("CHK-994321", "راننده - احمدی", "150,000,000", "1404/04/28", "پاس شده"),
            ("CHK-994322", "گمرک بندرعباس", "400,000,000", "1404/05/01", "صادر شده"),
            ("CHK-890126", "صنایع چوب آریا", "650,000,000", "1404/06/01", "نزد صندوق")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ثبت دریافت چک/نقد", "صدور چک جدید", "استعلام وضعیت صیاد", "راس‌گیری چک‌ها"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #4338ca; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)