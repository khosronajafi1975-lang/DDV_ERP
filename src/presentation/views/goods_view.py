from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class GoodsView(QWidget):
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

        title = QLabel("مدیریت کالا و انبار - DG05")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("کل اقلام ثبت‌شده", "1,420 قلم"),
            ("کالاهای در انبار", "840 قلم"),
            ("کالاهای خطرناک (DG)", "45 مورد"),
            ("کالاهای فاسدشدنی", "120 مورد")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #2563eb;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["کد کالا", "نام کالا", "دسته‌بندی", "وزن/حجم", "وضعیت انبار"])
        items = [
            ("G-101", "قطعات صنعتی", "ماشین‌آلات", "2.5 تن", "موجود"),
            ("G-102", "مواد شیمیایی پایه", "خطرناک", "500 کیلو", "قرنطینه"),
            ("G-103", "محصولات غذایی", "فاسدشدنی", "1.2 تن", "ترخیص فوری"),
            ("G-104", "الکترونیک و برد", "حساس", "300 کیلو", "موجود"),
            ("G-105", "پلاستیک و پلیمر", "پتروشیمی", "8 تن", "تخلیه کامل")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ثبت کالای جدید", "انبارگردانی", "برچسب‌گذاری کالا", "صدور حواله انبار"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #2563eb; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)