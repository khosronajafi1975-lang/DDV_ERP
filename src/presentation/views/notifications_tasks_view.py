from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class NotificationsTasksView(QWidget):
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

        title = QLabel("کارتابل وظایف و مدیریت اعلانات - DG16")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("وظایف باز اقدام فوری", "6 تسک"),
            ("وظایف در حال انجام", "14 تسک"),
            ("اعلانات خوانده نشده", "9 پیام"),
            ("انجام شده در این هفته", "45 تسک")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #e11d48;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["شناسه تسک", "عنوان وظیفه", "ارجاع به", "مهلت اقدام", "اولویت"])
        items = [
            ("TSK-108", "بررسی اسناد اظهارنامه گمرک رجایی", "امور گمرکی", "امروز 16:00", "بسیار بالا (فوری)"),
            ("TSK-109", "تمدید بیمه‌نامه کانتینرهای خط دوم", "واحد ترابری", "فردا 12:00", "متوسط"),
            ("TSK-110", "تسویه با رانندگان مسیر شمال", "امور مالی", "1404/04/25", "عادی"),
            ("TSK-111", "پاسخ به تیکت پشتیبانی شرکت مانا", "پشتیبانی CRM", "امروز 18:00", "بالا"),
            ("TSK-112", "به‌روزرسانی نرخ تعرفه ترانزیت جدید", "مدیریت بازرگانی", "1404/04/26", "متوسط")
        ]
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["ایجاد تسک جدید", "علامت‌گذاری انجام شد", "ارسال پیام سازمانی", "تنظیم یادآور پیامکی"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #e11d48; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)