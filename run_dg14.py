# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - Runner for DG-14 (Business Intelligence Management Dashboard)
"""
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from src.modules.dg14_bi_management.presentation.views.dg14_dashboard_view import DG14BIView


def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)

    font = app.font()
    font.setFamily("Segoe UI")
    app.setFont(font)

    window = QMainWindow()
    window.setWindowTitle("D.D.Vala ERP - [DG14] مدیریت هوش تجاری (BI)")
    window.resize(1420, 900)

    view = DG14BIView()
    window.setCentralWidget(view)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
