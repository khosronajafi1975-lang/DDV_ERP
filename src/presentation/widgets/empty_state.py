"""حالت خالی (Empty State) — جایگزین داده‌های ساختگی.

پیش از این، ۱۳ داشبورد مقادیر کاملاً ساختگی نمایش می‌دادند (مثلاً «۱,۲۴۸
پرونده» یا «۵۸.۴۹ میلیارد ریال درآمد») در حالی که پایگاه داده هیچ داده‌ای
نداشت. نتیجه، سه کتاب مالی متناقض در سه داشبورد مختلف بود.

طبق قانون R5، سامانه هرگز عدد ساختگی نمایش نمی‌دهد؛ اگر داده‌ای وجود ندارد،
حالت خالی با پیام شفاف نمایش داده می‌شود.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from src.presentation.styles.theme import theme

__all__ = ["EmptyState"]


class EmptyState(QFrame):
    """پیام «داده‌ای برای نمایش وجود ندارد» به‌همراه توضیح علت."""

    def __init__(
        self,
        title: str = "داده‌ای برای نمایش وجود ندارد",
        description: str = "",
        icon: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("emptyState")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet(
            f"""
            QFrame#emptyState {{
                background-color: {theme.palette.surface};
                border: 1px dashed {theme.palette.border};
                border-radius: {theme.radius.xl}px;
            }}
            QLabel#emptyIcon {{
                font-size: 28px;
            }}
            QLabel#emptyTitle {{
                color: {theme.palette.text_primary};
                font-size: {theme.typography.body_large}px;
                font-weight: 700;
            }}
            QLabel#emptyDescription {{
                color: {theme.palette.text_secondary};
                font-size: {theme.typography.caption}px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(theme.spacing.xxl, theme.spacing.xxl, theme.spacing.xxl, theme.spacing.xxl)
        layout.setSpacing(theme.spacing.sm)
        layout.addStretch(1)

        if icon:
            icon_label = QLabel(icon)
            icon_label.setObjectName("emptyIcon")
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setObjectName("emptyTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setWordWrap(True)
        layout.addWidget(title_label)

        if description:
            description_label = QLabel(description)
            description_label.setObjectName("emptyDescription")
            description_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            description_label.setWordWrap(True)
            layout.addWidget(description_label)

        layout.addStretch(1)
