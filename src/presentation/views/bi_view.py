from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class BiView(QWidget):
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

        title = QLabel("هوش تجاری و داشبوردهای تحلیلی (BI) - DG14")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("شاخص سود ناخالص عملیاتی", "+24.5% رشد"),
            ("میانگین زمان ترخیص و تحویل", "4.2 روز (کاهش 18%)"),
            ("شاخص وفاداری مشتریان (NPS)", "88 از 100"),
            ("بهره‌وری ناوگان باربری", "91.8%")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #6366f1;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["مسیر / خط تجاری", "حجم حمل (تن)", "درآمد ناخالص", "حاشیه سود خالص", "روند پیش‌بینی"])
        items = [
            ("بندرعباس -> تهران", "14,200 تن", "8,900,000,000 ریال", "32%", "رشد صعودی"),
            ("بازرگان -> تبریز/مرکز", "8,400 تن", "6,100,000,000 ریال", "28%", "پایدار"),
            ("سرخس -> مشهد", "5,100 تن", "3,400,000,000 ریال", "22%", "رشد ملایم"),
            ("بوشهر -> اصفهان", "3,900 تن", "2,850,000,000 ریال", "25%", "نیاز به تقویت بازاریابی"),
            ("تهران -> هاب بندر امام", "11,800 تن", "7,600,000,000 ریال", "30%", "رشد صعودی")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["تحلیل ماتریس SWOT", "پیش‌بینی جریان مالی (AI)", "داشبورد اختصاصی مدیران", "خروجی ماتریس داده"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #6366f1; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)