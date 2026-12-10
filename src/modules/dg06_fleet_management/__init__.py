"""ماژول DG06. کلاس داشبورد DG06FleetManagementView است؛ module_code برابر DG06.

ثبت در MainWindow این بسته نیست. تا وقتی alembic current روی
20261129_dg07_active_visas نباشد، مهاجرت 20261206_dg06_fleet_trade اجرا نمی‌شود.
"""
from src.modules.dg06_fleet_management.models import FleetVehicleModel

__all__ = ["FleetVehicleModel"]
