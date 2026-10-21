# -*- coding: utf-8 -*-
import sys
import os

# اضافه کردن مسیر اصلی پروژه به sys.path
sys.path.insert(0, os.path.abspath("."))

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

# ایمپورت ویوی ماژول DG03
from src.modules.dg03_partners_agents.presentation.views.dg03_dashboard_view import DG03PartnersAgentsView


def main():
    app = QApplication(sys.argv)
    
    # تنظیم فونت و جهت کلی برنامه روی راست‌به‌چپ (RTL)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setFont(QFont("Segoe UI", 10))

    window = QMainWindow()
    window.setWindowTitle("D.D.Vala ERP - [DG03] مدیریت شرکا و نمایندگان")
    window.resize(1366, 850)

    # بارگذاری ویجت داشبورد
    view = DG03PartnersAgentsView()
    window.setCentralWidget(view)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
