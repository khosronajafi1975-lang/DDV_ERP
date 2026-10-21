import sys
from PySide6.QtWidgets import QApplication
from src.modules.dg16_notifications_tasks.presentation.views.dg16_dashboard_view import DG16NotificationsTasksDashboardView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG16NotificationsTasksDashboardView()
    window.show()
    sys.exit(app.exec())
