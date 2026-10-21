# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - Runner for DG-13 (Reports Management Dashboard)
"""
import sys
import os

# اضافه کردن ریشه پروژه به sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from src.modules.dg13_reports_management.presentation.views.dg13_dashboard_view import DG13ReportsView


def main():
    app = QApplication(sys.argv)
    
    # اعمال کامل چیدمان راست‌چین
    app.setLayoutDirection(Qt.RightToLeft)

    font = app.font()
    font.setFamily("Segoe UI")
    app.setFont(font)

    window = QMainWindow()
    window.setWindowTitle("D.D.Vala ERP - [DG13] مدیریت گزارش‌ها")
    window.resize(1420, 900)

    view = DG13ReportsView()
    window.setCentralWidget(view)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
