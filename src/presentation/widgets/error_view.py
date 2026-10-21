"""نمایش خطای بارگذاری ماژول.

پیش از این، خطای بارگذاری ماژول در ``src/presentation/main_window.py`` با یک
``except Exception: pass`` کاملاً بلعیده می‌شد و کاربر فقط یک صفحهٔ خالی
می‌دید. این ویجت خطا را **صریح** به کاربر نمایش می‌دهد و جزئیات فنی را در
قابلیت بازشدن ثبت می‌کند.
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from src.presentation.styles.theme import theme

logger = logging.getLogger("DDV_ERP.Presentation.ErrorView")

__all__ = ["ErrorView", "ModuleLoadErrorView"]


class ErrorView(QFrame):
    """نمایش یک خطای قابل‌مشاهده به کاربر."""

    def __init__(
        self,
        title: str,
        message: str,
        detail: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("errorView")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        palette = theme.palette
        self.setStyleSheet(
            f"""
            QFrame#errorView {{
                background-color: {palette.red_50};
                border: 1px solid {palette.red_200};
                border-radius: {theme.radius.xl}px;
            }}
            QLabel#errorTitle {{
                color: {palette.red_700};
                font-size: {theme.typography.body_large}px;
                font-weight: 700;
            }}
            QLabel#errorMessage {{
                color: {palette.red_800};
                font-size: {theme.typography.body}px;
            }}
            QLabel#errorDetail {{
                color: {palette.slate_400};
                font-size: {theme.typography.small}px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName("errorTitle")
        title_label.setWordWrap(True)

        message_label = QLabel(message)
        message_label.setObjectName("errorMessage")
        message_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(message_label)

        if detail:
            detail_label = QLabel(detail)
            detail_label.setObjectName("errorDetail")
            detail_label.setWordWrap(True)
            detail_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            layout.addWidget(detail_label)

    @staticmethod
    def make(title: str, message: str, detail: str = "") -> ErrorView:
        """ساخت و ثبت یک نمای خطا در لاگ."""
        logger.error("%s | %s | %s", title, message, detail)
        return ErrorView(title, message, detail)


class ModuleLoadErrorView(ErrorView):
    """نمای خطای اختصاصی برای شکست بارگذاری یک ماژول DG."""

    def __init__(self, code: str, title: str, exc: BaseException, parent=None) -> None:
        super().__init__(
            title=f"بارگذاری ماژول {code} ناموفق بود",
            message="این ماژول به دلیل خطای زیر بارگذاری نشد. لطفاً لاگ سامانه را بررسی کنید.",
            detail=f"{type(exc).__name__}: {exc}",
            parent=parent,
        )
        logger.exception("بارگذاری ماژول %s (%s) ناموفق بود", code, title)
