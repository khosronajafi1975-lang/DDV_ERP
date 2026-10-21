# -*- coding: utf-8 -*-
import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

# افزودن مسیر ریشه به sys.path جهت پیدا کردن ماژول‌ها
import os
sys.path.insert(0, os.path.abspath("."))

from src.modules.dg02_customer_management.presentation.views.dg02_dashboard_view import DG02CustomerManagementView

def main():
    app = QApplication(sys.argv)
    
    # تنظیم فونت استاندارد محیط کاربری
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    window = QMainWindow()
    window.setWindowTitle("D.D.Vala ERP - [DG02] پیش‌نمایش مستقل داشبورد ارتباط با مشتریان")
    window.resize(1280, 850)
    
    # ساخت و بارگذاری ویجت داشبورد
    dashboard = DG02CustomerManagementView()
    window.setCentralWidget(dashboard)
    
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
