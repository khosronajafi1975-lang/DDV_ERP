import sys
from PySide6.QtWidgets import QApplication
from src.modules.dg18_access_management.presentation.views.dg18_dashboard_view import DG18AccessManagementDashboardView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG18AccessManagementDashboardView()
    window.show()
    sys.exit(app.exec())
