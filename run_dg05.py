# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.abspath("."))

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from src.modules.dg05_cargo_goods.presentation.views.dg05_dashboard_view import DG05CargoGoodsView

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setFont(QFont("Segoe UI", 10))

    win = QMainWindow()
    win.setWindowTitle("D.D.Vala ERP - [DG05] مدیریت کالا")
    win.resize(1366, 850)

    view = DG05CargoGoodsView()
    win.setCentralWidget(view)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
