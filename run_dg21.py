import sys
from pathlib import Path

# ثبت مسیر ریشه پروژه در sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication

try:
    from src.modules.dg21_management_dashboard.presentation.views.dg21_dashboard_view import DG21DashboardView
except ModuleNotFoundError:
    try:
        from src.modules.dg21_executive_dashboard.presentation.views.dg21_dashboard_view import DG21DashboardView
    except ModuleNotFoundError:
        from src.modules.dg21_management_dashboard.views.dg21_dashboard_view import DG21DashboardView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    view = DG21DashboardView()
    view.show()
    sys.exit(app.exec())
