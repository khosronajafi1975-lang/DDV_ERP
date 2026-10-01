from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QTableWidget, QTableWidgetItem
)

class SystemSettingsView(QWidget):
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

        title = QLabel("تنظیمات هسته سیستم، پایگاه‌داده و پیکربندی - DG19")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0f172a;")
        main.addWidget(title)

        stats = QGridLayout()
        stat_items = [
            ("نسخه موتور ERP", "v2.5.0 Production"),
            ("وضعیت پایگاه‌داده", "PostgreSQL 16 (Connected)"),
            ("فضای دیسک باقیمانده", "142 GB آزاد"),
            ("آخرین فایل پشتیبان", "امروز 03:00 AM (موفق)")
        ]
        for i, (t, v) in enumerate(stat_items):
            box = QFrame()
            box.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px;")
            lay = QVBoxLayout(box)
            lay.addWidget(QLabel(t))
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #334155;")
            lay.addWidget(v_lbl)
            stats.addWidget(box, 0, i)
        main.addLayout(stats)

        headers = ["پارامتر پیکربندی", "مقدار فعلی", "محدوده مجاز", "وضعیت سرویس", "توضیحات"]
        items = [
            ["DB_POOL_SIZE", "20", "5 - 100", "فعال و بهینه", "حداکثر کانکشن همزمان دیتابیس"],
            ["SESSION_TIMEOUT_MIN", "60", "15 - 480 دقیقه", "فعال", "مدت زمان انقضای خودکار سشن"],
            ["BACKUP_AUTO_DAILY", "True", "Boolean", "فعال (ساعت 03:00)", "تهیه بک‌آپ خودکار شبانه"],
            ["SMS_GATEWAY_PROVIDER", "Kavenegar REST API", "Active API", "متصل", "درگاه ارسال پیامک‌های سیستمی"],
            ["LOG_LEVEL", "INFO", "DEBUG/INFO/WARN/ERROR", "پایدار", "سطح لاگینگ رویدادهای سرور"]
        ]
        table = QTableWidget(len(items), len(headers))
        table.setHorizontalHeaderLabels(headers)
        for r, row in enumerate(items):
            for c, val in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(val))
        main.addWidget(table)

        tools = QHBoxLayout()
        for action in ["پشتیبان‌گیری دستی (Backup)", "تست اتصال به سرورها", "پاک‌سازی حافظه کَش", "ذخیره تنظیمات"]:
            btn = QPushButton(action)
            btn.setStyleSheet("background: #334155; color: white; border: none; border-radius: 8px; padding: 8px 14px;")
            tools.addWidget(btn)
        tools.addStretch()
        main.addLayout(tools)
        main.addStretch()

        scroll.setWidget(wrap)
        root.addWidget(scroll)

