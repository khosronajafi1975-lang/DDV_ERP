# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.abspath("."))

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from src.modules.dg07_driver_management.presentation.views.dg07_dashboard_view import DG07DriverManagementView

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setFont(QFont("Segoe UI", 10))

    win = QMainWindow()
    win.setWindowTitle("D.D.Vala ERP - [DG07] مدیریت رانندگان")
    win.resize(1366, 850)

    view = DG07DriverManagementView()
    win.setCentralWidget(view)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
