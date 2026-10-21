# -*- coding: utf-8 -*-
"""نمای «محتوایی در دسترس نیست» برای ماژول‌های بدون پیاده‌سازی.

این ویجت جایگزین دو پیاده‌سازی تکراری و مردهٔ ``PlaceholderPage`` در
``src/presentation/widgets/placeholder_page.py`` و
``src/presentation/navigation_shell.py`` شد. تفاوت با نسخهٔ قبلی این است که
این‌بار کاربر **دقیقاً می‌داند** چه چیزی آماده نیست و چه زمانی انتظار داشته باشد.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

__all__ = ["ModulePlaceholderView"]


class ModulePlaceholderView(QFrame):
    """نمای خالی با پیام شفاف برای ماژول‌های در حال توسعه."""

    def __init__(self, code: str, title: str, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("modulePlaceholder")
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet(
            """
            QFrame#modulePlaceholder {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            QLabel#placeholderTitle {
                color: #0F172A;
                font-size: 16px;
                font-weight: 700;
            }
            QLabel#placeholderBody {
                color: #64748B;
                font-size: 13px;
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(12)
        layout.addStretch(1)

        title_label = QLabel(f"{title} ({code})")
        title_label.setObjectName("placeholderTitle")
        title_label.setAlignment(Qt.AlignCenter)

        body_label = QLabel(
            "این ماژول در مرحلهٔ جاری توسعهٔ پروژه قرار دارد و هنوز "
            "پیاده‌سازی نشده است."
        )
        body_label.setObjectName("placeholderBody")
        body_label.setAlignment(Qt.AlignCenter)
        body_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(body_label)
        layout.addStretch(1)
