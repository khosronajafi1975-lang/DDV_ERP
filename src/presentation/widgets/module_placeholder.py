"""نمای «محتوایی در دسترس نیست» برای ماژول‌های بدون پیاده‌سازی.

این ویجت جایگزین دو پیاده‌سازی تکراری و مردهٔ ``PlaceholderPage`` در
``src/presentation/widgets/placeholder_page.py`` و
``src/presentation/navigation_shell.py`` شد. تفاوت با نسخهٔ قبلی این است که
این‌بار کاربر **دقیقاً می‌داند** چه چیزی آماده نیست و چه زمانی انتظار داشته باشد.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from src.presentation.styles.theme import theme

__all__ = ["ModulePlaceholderView"]


class ModulePlaceholderView(QFrame):
    """نمای خالی با پیام شفاف برای ماژول‌های در حال توسعه."""

    def __init__(self, code: str, title: str, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("modulePlaceholder")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        palette = theme.palette
        self.setStyleSheet(
            f"""
            QFrame#modulePlaceholder {{
                background-color: {palette.surface};
                border: 1px solid {palette.border};
                border-radius: {theme.radius.xl}px;
            }}
            QLabel#placeholderTitle {{
                color: {palette.text_primary};
                font-size: {theme.typography.title}px;
                font-weight: 700;
            }}
            QLabel#placeholderBody {{
                color: {palette.text_secondary};
                font-size: {theme.typography.body_large}px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(12)
        layout.addStretch(1)

        title_label = QLabel(f"{title} ({code})")
        title_label.setObjectName("placeholderTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        body_label = QLabel("این ماژول در مرحلهٔ جاری توسعهٔ پروژه قرار دارد و هنوز پیاده‌سازی نشده است.")
        body_label.setObjectName("placeholderBody")
        body_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        body_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(body_label)
        layout.addStretch(1)
