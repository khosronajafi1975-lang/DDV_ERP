# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.abspath("."))

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from src.modules.dg10_financial_accounting.presentation.views.dg10_dashboard_view import DG10FinancialAccountingView

def main():
    app = QApplication(sys.argv)
    # اجبار به چیدمان چپ به راست در کل اپلیکیشن برای این ماژول
    app.setLayoutDirection(Qt.LeftToRight) 
    
    win = QMainWindow()
    win.setWindowTitle("D.D.Vala ERP - [DG10] LTR Financial Dashboard")
    win.resize(1300, 800)
    
    view = DG10FinancialAccountingView()
    win.setCentralWidget(view)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
