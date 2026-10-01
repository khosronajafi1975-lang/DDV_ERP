from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class FinanceAccountingView(QWidget):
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

        title = QLabel("امور مالی و حسابداری جامع - DG10")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("گردش بستانکاران", "14,850,000,000 ریال"),
            ("مجموع بدهکاران", "8,320,000,000 ریال"),
            ("اسناد در انتظار تایید", "12 سند"),
            ("سود ناخالص دوره", "4,200,000,000 ریال")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #059669;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["شماره سند", "تاریخ سند", "شرح عملیات", "مبلغ (ریال)", "وضعیت"])
        items = [
            ("ACC-9011", "1404/04/20", "ثبت سند ترخیص پرونده واردات", "1,200,000,000", "تایید نهایی"),
            ("ACC-9012", "1404/04/20", "پرداخت کرایه حمل ناوگان کانتینری", "850,000,000", "تایید نهایی"),
            ("ACC-9013", "1404/04/21", "پیش‌دریافت مشتری بازرگانی فرتاک", "3,500,000,000", "موقت"),
            ("ACC-9014", "1404/04/21", "حقوق و دستمزد رانندگان خطی", "920,000,000", "در انتظار بررسی"),
            ("ACC-9015", "1404/04/22", "کارمزد و عوارض گمرکی بندر شهید رجایی", "430,000,000", "تایید نهایی")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ثبت سند دوبل", "تراز آزمایشی", "صورت سود و زیان", "بستن حساب‌ها"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #059669; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)