# -*- coding: utf-8 -*-
"""مرکز توزیع توکن‌های طراحی (Single Source of Truth)."""

from __future__ import annotations
from src.presentation.styles.colors import BrandColors
from src.presentation.styles.dimensions import Dimensions
from src.presentation.styles.typography import Typography


class DesignTokens:
    colors = BrandColors()
    dims = Dimensions()
    typo = Typography()

    @classmethod
    def get_button_style(cls, bg_color: str, text_color: str = "#FFFFFF") -> str:
        """تولید استایل دکمه‌های فرم طبق استانداردهای تعریف‌شده."""
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: {text_color};
                font-family: {cls.typo.FONT_FAMILY};
                font-size: {cls.typo.FONT_SIZE_BODY_SM}px;
                font-weight: {cls.typo.WEIGHT_SEMIBOLD};
                border-radius: {cls.dims.BTN_RADIUS}px;
                padding-left: {cls.dims.BTN_HORIZONTAL_PADDING}px;
                padding-right: {cls.dims.BTN_HORIZONTAL_PADDING}px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: {bg_color}D9;
            }}
            QPushButton:disabled {{
                background-color: {cls.colors.DISABLED_BG};
                color: {cls.colors.DISABLED_TEXT};
            }}
        """
