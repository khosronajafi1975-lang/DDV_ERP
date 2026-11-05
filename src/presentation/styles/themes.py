# -*- coding: utf-8 -*-
"""پوسته‌ها و استایل‌شیت‌های سراسری نرم‌افزار DDV_ERP."""

from __future__ import annotations
from src.presentation.styles.colors import BrandColors
from src.presentation.styles.dimensions import Dimensions
from src.presentation.styles.typography import Typography


class AppTheme:
    """تولیدکننده استایل‌شیت یکپارچه سازمانی."""

    @classmethod
    def get_global_stylesheet(cls) -> str:
        c = BrandColors
        d = Dimensions
        t = Typography

        return f"""
        /* استایل عمومی پنجره و فونت */
        QWidget {{
            font-family: {t.FONT_FAMILY};
            color: {c.TEXT_PRIMARY};
        }}

        /* فیلدهای ورودی متنی و کمبوباکس‌ها */
        QLineEdit, QComboBox, QSpinBox, QDateEdit {{
            background-color: {c.BG_CARD};
            border: 1px solid {c.BORDER_INPUT};
            border-radius: 6px;
            padding: 6px 10px;
            min-height: 28px;
            font-size: {t.FONT_SIZE_BODY}px;
            color: {c.TEXT_PRIMARY};
        }}

        QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
            border: 1.5px solid {c.BLUE_ACCENT};
            background-color: #FFFFFF;
        }}

        /* جداول داده */
        QTableWidget, QTableView {{
            background-color: {c.BG_CARD};
            border: 1px solid {c.BORDER_LIGHT};
            border-radius: 8px;
            gridline-color: #EDF2F7;
            selection-background-color: {c.BLUE_LIGHT};
            selection-color: {c.NAVY_PRIMARY};
            font-size: {t.FONT_SIZE_BODY_SM}px;
        }}

        QHeaderView::section {{
            background-color: #F8FAFC;
            color: {c.TEXT_MUTED};
            font-weight: {t.WEIGHT_SEMIBOLD};
            border: none;
            border-bottom: 2px solid {c.BORDER_LIGHT};
            padding: 8px;
            font-size: {t.FONT_SIZE_BODY_SM}px;
        }}

        /* اسکرول‌بار مینیمال و صنعتی */
        QScrollBar:vertical {{
            background: #F1F5F9;
            width: 8px;
            margin: 0;
            border-radius: 4px;
        }}

        QScrollBar::handle:vertical {{
            background: #CBD5E1;
            min-height: 24px;
            border-radius: 4px;
        }}

        QScrollBar::handle:vertical:hover {{
            background: #94A3B8;
        }}

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        """
