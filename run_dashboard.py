import sys
import os
sys.path.append(os.getcwd())
from PySide6.QtWidgets import QApplication
from src.presentation.views.dashboard_shell import DashboardShell

def main():
    app = QApplication(sys.argv)
    window = DashboardShell()
    window.showMaximized()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
