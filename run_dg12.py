# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - Runner for DG-12 (Bank & Currency Management Dashboard)
"""
import sys
import os

# اضافه کردن ریشه به مسیر پایتون
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from src.modules.dg12_bank_and_currency.presentation.views.dg12_dashboard_view import DG12BankCurrencyView


def main():
    app = QApplication(sys.argv)
    
    # اجبار چیدمان کامل راست‌چین در سطح برنامه
    app.setLayoutDirection(Qt.RightToLeft)

    font = app.font()
    font.setFamily("Segoe UI")
    app.setFont(font)

    window = QMainWindow()
    window.setWindowTitle("D.D.Vala ERP - [DG12] مدیریت بانک و ارز")
    window.resize(1380, 850)

    view = DG12BankCurrencyView()
    window.setCentralWidget(view)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
