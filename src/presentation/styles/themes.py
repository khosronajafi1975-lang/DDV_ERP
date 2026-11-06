# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - ?????????? ?????? ??????
???????? ???? ?? ???????? Light ? Dark ?? ??????? ? ??????? ????
"""

from src.presentation.styles.typography import Typography, resolve_ui_font


class AppTheme:
    """???? ?????? ? ????? ?????????? ?????? ??????"""

    @classmethod
    def get_global_stylesheet(cls, dark_mode: bool = False) -> str:
        """????? ?????????? ???? QSS ?????? ?? ???? ???? ?? ????"""
        font_family = Typography.FONT_FAMILY

        if dark_mode:
            bg_app = "#0F172A"          # Slate 900
            bg_surface = "#1E293B"      # Slate 800
            bg_elevated = "#334155"     # Slate 700
            border_color = "#334155"
            border_focus = "#38BDF8"    # Sky 400
            text_primary = "#F8FAFC"    # Slate 50
            text_secondary = "#94A3B8"  # Slate 400
            btn_primary_bg = "#2563EB"  # Blue 600
            btn_primary_hover = "#1D4ED8"
            tbl_alt_row = "#1E293B"
            tbl_row = "#0F172A"
            input_bg = "#1E293B"
        else:
            bg_app = "#F8FAFC"          # Slate 50
            bg_surface = "#FFFFFF"
            bg_elevated = "#F1F5F9"     # Slate 100
            border_color = "#CBD5E1"    # Slate 300
            border_focus = "#0284C7"    # Sky 600
            text_primary = "#0F172A"    # Slate 900
            text_secondary = "#64748B"  # Slate 500
            btn_primary_bg = "#0284C7"  # Sky 600
            btn_primary_hover = "#0369A1"
            tbl_alt_row = "#F8FAFC"
            tbl_row = "#FFFFFF"
            input_bg = "#FFFFFF"

        return f"""
        * {{
            font-family: {font_family};
            color: {text_primary};
        }}

        QMainWindow, QDialog, QWidget#root_container {{
            background-color: {bg_app};
        }}

        QFrame#card, QFrame.card, QGroupBox {{
            background-color: {bg_surface};
            border: 1px solid {border_color};
            border-radius: 8px;
            padding: 8px;
        }}

        QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
            background-color: {input_bg};
            color: {text_primary};
            border: 1px solid {border_color};
            border-radius: 6px;
            padding: 6px 10px;
            selection-background-color: {btn_primary_bg};
        }}

        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{
            border: 1.5px solid {border_focus};
        }}

        QComboBox::drop-down {{
            subcontrol-origin: padding;
            subcontrol-position: top left;
            width: 24px;
            border-left: 1px solid {border_color};
        }}

        QComboBox QAbstractItemView {{
            background-color: {bg_surface};
            color: {text_primary};
            border: 1px solid {border_color};
            selection-background-color: {btn_primary_bg};
            selection-color: #FFFFFF;
        }}

        QPushButton {{
            background-color: {bg_elevated};
            color: {text_primary};
            border: 1px solid {border_color};
            border-radius: 6px;
            padding: 6px 14px;
            font-weight: 500;
        }}

        QPushButton:hover {{
            background-color: {border_color};
        }}

        QPushButton#primary_button {{
            background-color: {btn_primary_bg};
            color: #FFFFFF;
            border: none;
        }}

        QPushButton#primary_button:hover {{
            background-color: {btn_primary_hover};
        }}

        QTableView, QTableWidget {{
            background-color: {tbl_row};
            alternate-background-color: {tbl_alt_row};
            color: {text_primary};
            border: 1px solid {border_color};
            border-radius: 6px;
            gridline-color: {border_color};
            selection-background-color: {btn_primary_bg};
            selection-color: #FFFFFF;
        }}

        QHeaderView::section {{
            background-color: {bg_elevated};
            color: {text_primary};
            padding: 8px;
            border: 1px solid {border_color};
            font-weight: bold;
        }}

        QScrollBar:vertical {{
            background: {bg_app};
            width: 10px;
            margin: 0;
            border-radius: 5px;
        }}

        QScrollBar::handle:vertical {{
            background: {border_color};
            min-height: 20px;
            border-radius: 5px;
        }}

        QScrollBar::handle:vertical:hover {{
            background: {text_secondary};
        }}

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}

        QCheckBox {{
            spacing: 8px;
            color: {text_primary};
        }}
        """
