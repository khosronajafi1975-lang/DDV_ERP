import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

class MockDatabaseManager:
    def __init__(self):
        self.session_factory = None
    def close(self):
        pass

def main():
    print(">>> [Ninja] در حال اجرای رابط کاربری D.D.Vala ERP...")
    
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    
    db_mgr = MockDatabaseManager()

    from src.presentation.main_window import MainWindow
    window = MainWindow(db_manager=db_mgr)
    window.show()
    
    print(">>> [Ninja] پنجره نمایش داده شد.")
    sys.exit(app.exec())

if __name__ == "__main__":
    main()