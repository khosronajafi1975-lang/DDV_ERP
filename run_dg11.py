# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - Runner for DG-11 (Treasury Management Dashboard)
"""
import sys
import os

# افزودن مسیر ریشه پروژه
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from src.modules.dg11_treasury_management.presentation.views.dg11_dashboard_view import DG11TreasuryView


def main():
    app = QApplication(sys.argv)
    
    # اعمال کامل چیدمان راست‌چین
    app.setLayoutDirection(Qt.RightToLeft)

    font = app.font()
    font.setFamily("Segoe UI")
    app.setFont(font)

    window = QMainWindow()
    window.setWindowTitle("D.D.Vala ERP - [DG11] مدیریت خزانه‌داری")
    window.resize(1350, 880)

    view = DG11TreasuryView()
    window.setCentralWidget(view)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
