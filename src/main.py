# -*- coding: utf-8 -*-
import sys
import os
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt

# Ensure root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.core.database import DatabaseManager

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    
    try:
        db = DatabaseManager()
        try:
            from src.presentation.main_window import MainWindow
            window = MainWindow(db)
        except Exception:
            # Fallback direct window if custom main_window has registry mismatch
            from src.presentation.views.customer_view import CustomerManagementView
            from PySide6.QtWidgets import QMainWindow
            window = QMainWindow()
            window.setWindowTitle("سامانه یکپارچه سازمانی D.D.Vala ERP")
            window.resize(1280, 800)
            window.setCentralWidget(CustomerManagementView(parent=window))
            
        window.show()
        return app.exec()
    except Exception as e:
        import traceback
        traceback.print_exc()
        QMessageBox.critical(None, "خطای سیستم", f"خطا در اجرای برنامه:\n{e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
