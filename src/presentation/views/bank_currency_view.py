from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class BankCurrencyView(QWidget):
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

        title = QLabel("مدیریت بانک و عملیات ارزی - DG12")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("موجودی ریالی بانک‌ها", "32,450,000,000 ریال"),
            ("موجودی درهم (AED)", "420,000 AED"),
            ("موجودی دلار (USD)", "125,000 USD"),
            ("موجودی یورو (EUR)", "85,000 EUR")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #0284c7;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["نام بانک / صرافی", "شماره حساب / شبا", "نوع ارز", "موجودی لحظه‌ای", "آخرین مغایرت‌گیری"])
        items = [
            ("بانک ملت - شعبه مرکزی", "IR120120000000012345678901", "ریال (IRR)", "18,200,000,000", "تطبیق کامل"),
            ("بانک تجارت - ارزی", "IR880180000000098765432100", "دلار (USD)", "125,000", "تطبیق کامل"),
            ("صرافی دبی پارس", "DXB-ACC-449102", "درهم (AED)", "420,000", "در حال بررسی"),
            ("بانک سامان - شرکتی", "IR450560000000033221144556", "ریال (IRR)", "14,250,000,000", "تطبیق کامل"),
            ("بانک ملی - ارزی بازرگان", "IR900170000000066554433221", "یورو (EUR)", "85,000", "تطبیق کامل")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ثبت حواله ارزی", "مغایرت‌گیری بانکی", "ثبت نرخ برابری ارز", "انتقال بین‌بانکی"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #0284c7; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)