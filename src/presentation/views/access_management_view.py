from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class AccessManagementView(QWidget):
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

        title = QLabel("مدیریت کاربران، سطوح دسترسی و امنیت (RBAC) - DG18")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("کاربران فعال سیستم", "54 کاربر"),
            ("نقش‌های امنیتی تعریف‌شده", "8 نقش سازمانی"),
            ("نشست‌های فعال لحظه‌ای", "19 نشست"),
            ("تلاش‌های ناموفق ورود", "0 مورد در 24h")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #9333ea;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        headers = ["نام کاربری", "نام پرسنل", "نقش سازمانی", "احراز هویت دو مرحله‌ای (2FA)", "وضعیت حساب"]
        items = [
            ["admin_rezaei", "امیر رضایی", "مدیر ارشد سامانه (SuperAdmin)", "فعال", "فعال"],
            ["fin_karimi", "زهرا کریمی", "مدیر مالی و حسابداری", "فعال", "فعال"],
            ["ops_ahmadi", "سهراب احمدی", "سرپرست عملیات ترانزیت", "فعال", "فعال"],
            ["customs_moradi", "حامد مرادی", "کارشناس ارشد ترخیص گمرکی", "غیرفعال", "فعال"],
            ["support_rostami", "الهام رستمی", "کارشناس ارتباط با مشتریان", "فعال", "فعال"]
        ]
        table = QTableWidget(len(items), len(headers))
        table.setHorizontalHeaderLabels(headers)
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["تعریف کاربر جدید", "ماتریس دسترسی نقش‌ها", "گزارش ممیزی امنیتی (Audit Log)", "بستن نشست‌های فعال"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #9333ea; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)
