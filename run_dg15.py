import sys
from pathlib import Path

# ثبت قطعی مسیر ریشه پروژه در sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication

# ایمپورت مطابق معماری استاندارد چهارلایه
try:
    from src.modules.dg15_tracking_management.presentation.views.dg15_dashboard_view import DG15DashboardView
except ModuleNotFoundError:
    # فال‌بک در صورتی که فایل ویو در مسیر بدون presentation باشد
    from src.modules.dg15_tracking_management.views.dg15_dashboard_view import DG15DashboardView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    view = DG15DashboardView()
    view.show()
    sys.exit(app.exec())
