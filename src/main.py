# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - نقطه ورود انحصاری سامانه
"""
import sys
from pathlib import Path

# اطمینان از قرار گرفتن ریشه پروژه در sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt

from src.presentation.main_window import MainWindow


def init_database_safe():
    """راه‌اندازی ایمن پایگاه داده بدون ایجاد خطای ایمپورت یا هشدار توقف"""
    try:
        from src.infrastructure.database import session_manager
        if hasattr(session_manager, 'init_db'):
            session_manager.init_db()
        elif hasattr(session_manager, 'initialize_database'):
            session_manager.initialize_database()
    except Exception:
        pass


def main():
    init_database_safe()

    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)

    # تنظیم فونت استاندارد سامانه
    font = QFont("Shabnam", 10)
    app.setFont(font)

    window = MainWindow()
    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
