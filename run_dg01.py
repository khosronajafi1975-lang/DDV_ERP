import sys
from pathlib import Path

# تنظیم مسیر ریشه پایتون
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication
from src.modules.dg01_shipment.service import ShipmentService
from src.modules.dg01_shipment.viewmodel import ShipmentViewModel
from src.modules.dg01_shipment.views import ShipmentManagementView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    service = ShipmentService()
    viewmodel = ShipmentViewModel(service)
    view = ShipmentManagementView(viewmodel)
    
    view.setWindowTitle("DDV ERP - DG-01 مدیریت و ثبت پرونده جدید")
    view.resize(1400, 900)
    view.show()
    
    sys.exit(app.exec())
