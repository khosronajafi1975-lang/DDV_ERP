"""کارت بخش/زیرماژول — جایگزین واحد برای ۹ پیاده‌سازی تکراری.

پیش از این، هر ماژول DG کلاس کارت خودش را داشت (``SubmoduleCard``،
``PartnerSubmoduleCard``، ``TransportSubmoduleCard``، ``GoodsSubmoduleCard``،
``FleetSubmoduleCard``، ``DriverSubmoduleCard``، ``CustomsSubmoduleCard``،
``DocumentSubmoduleCard``، ``FinancialSubmoduleCard``) که همگی یک QSS دوازده
خطی تقریباً یکسان داشتند و تنها تفاوتشان نام ``objectName`` بود.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from src.presentation.styles.theme import theme

__all__ = ["SectionCard"]


class SectionCard(QFrame):
    """کارت یک بخش یا زیرماژول با نشان، عنوان، شرح و پیوند اختیاری."""

    def __init__(
        self,
        title: str,
        description: str = "",
        icon: str = "",
        badge: str = "",
        accent: str | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("sectionCard")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        palette = theme.palette
        accent_color = accent or palette.sky_600
        self.setStyleSheet(
            f"""
            QFrame#sectionCard {{
                background-color: {palette.surface};
                border: 1px solid {palette.border};
                border-right: 3px solid {accent_color};
                border-radius: {theme.radius.lg}px;
            }}
            QLabel#sectionIcon {{
                background-color: {palette.slate_100};
                border-radius: {theme.radius.md}px;
                font-size: {theme.typography.title}px;
                color: {accent_color};
            }}
            QLabel#sectionTitle {{
                color: {palette.text_primary};
                font-size: {theme.typography.body_large}px;
                font-weight: 700;
            }}
            QLabel#sectionDescription {{
                color: {palette.text_secondary};
                font-size: {theme.typography.caption}px;
            }}
            QLabel#sectionBadge {{
                color: {accent_color};
                background-color: {palette.slate_100};
                border-radius: {theme.radius.sm}px;
                font-size: {theme.typography.caption}px;
                font-weight: 700;
            }}
            """
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.md)

        text_column = QVBoxLayout()
        text_column.setSpacing(theme.spacing.xxs)

        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")
        title_label.setWordWrap(True)
        text_column.addWidget(title_label)

        if description:
            description_label = QLabel(description)
            description_label.setObjectName("sectionDescription")
            description_label.setWordWrap(True)
            text_column.addWidget(description_label)

        layout.addLayout(text_column)
        layout.addStretch(1)

        if badge:
            badge_label = QLabel(badge)
            badge_label.setObjectName("sectionBadge")
            badge_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            badge_label.setFixedSize(28, 18)
            layout.addWidget(badge_label)

        if icon:
            icon_label = QLabel(icon)
            icon_label.setObjectName("sectionIcon")
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_label.setFixedSize(40, 40)
            layout.addWidget(icon_label)
