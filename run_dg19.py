import sys
from PySide6.QtWidgets import QApplication
from src.modules.dg19_system_settings.presentation.views.dg19_dashboard_view import DG19SystemSettingsDashboardView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG19SystemSettingsDashboardView()
    window.show()
    sys.exit(app.exec())
