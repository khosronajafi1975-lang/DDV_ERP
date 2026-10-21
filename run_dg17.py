import sys
from PySide6.QtWidgets import QApplication
from src.modules.dg17_search_management.presentation.views.dg17_dashboard_view import DG17SearchManagementDashboardView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG17SearchManagementDashboardView()
    window.show()
    sys.exit(app.exec())
