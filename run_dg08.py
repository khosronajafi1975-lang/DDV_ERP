# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.abspath("."))

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from src.modules.dg08_customs_clearance.presentation.views.dg08_dashboard_view import DG08CustomsClearanceView

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setFont(QFont("Segoe UI", 10))

    win = QMainWindow()
    win.setWindowTitle("D.D.Vala ERP - [DG08] مدیریت گمرک و ترخیص")
    win.resize(1366, 850)

    view = DG08CustomsClearanceView()
    win.setCentralWidget(view)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
