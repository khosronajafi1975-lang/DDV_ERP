from __future__ import annotations

from typing import List, Optional
from PySide6.QtCore import QObject, Signal

from src.core.identifiers import GUID
from src.modules.dg06_fleet_management.models import FleetVehicleModel
from src.modules.dg06_fleet_management.service import FleetService


class FleetViewModel(QObject):
    """
    ویومدل واسط میان لایه ارائه‌کننده PySide6 و سرویس پایگاه‌داده ناوگان.
    """

    vehicles_loaded = Signal(list)
    vehicle_registered = Signal(object)
    operation_failed = Signal(str)
    status_updated = Signal(object)

    def __init__(self, service: FleetService) -> None:
        super().__init__()
        self.service = service
        self._vehicles: List[FleetVehicleModel] = []

    @property
    def vehicles(self) -> List[FleetVehicleModel]:
        return self._vehicles

    def load_vehicles(self) -> None:
        try:
            self._vehicles = self.service.list_vehicles()
            self.vehicles_loaded.emit(self._vehicles)
        except Exception as exc:
            self.operation_failed.emit(f"خطا در دریافت فهرست ناوگان: {str(exc)}")

    def register_vehicle(
        self,
        plate_number: str,
        vehicle_type: str,
        brand: str,
        model: str,
        model_year: int,
        capacity_tons: float,
        gps_device_id: Optional[str] = None,
        notes: Optional[str] = None,
        current_user: str = "current_user",
    ) -> None:
        if not plate_number.strip():
            self.operation_failed.emit("شماره پلاک ناوگان الزامی است.")
            return

        if not vehicle_type.strip():
            self.operation_failed.emit("نوع وسیله نقلیه باید مشخص شود.")
            return

        if capacity_tons <= 0:
            self.operation_failed.emit("ظرفیت بارگیری باید بزرگتر از صفر باشد.")
            return

        try:
            new_vehicle = self.service.register_vehicle(
                plate_number=plate_number.strip(),
                vehicle_type=vehicle_type.strip(),
                brand=brand.strip(),
                model=model.strip(),
                model_year=model_year,
                capacity_tons=capacity_tons,
                gps_device_id=gps_device_id.strip() if gps_device_id else None,
                notes=notes.strip() if notes else None,
                current_user=current_user,
            )
            self._vehicles.insert(0, new_vehicle)
            self.vehicle_registered.emit(new_vehicle)
            self.load_vehicles()
        except ValueError as val_err:
            self.operation_failed.emit(str(val_err))
        except Exception as exc:
            self.operation_failed.emit(f"خطای سیستمی در ثبت خودرو: {str(exc)}")

    def change_vehicle_status(
        self,
        vehicle_id: GUID,
        new_status: str,
        current_user: str = "current_user",
    ) -> None:
        try:
            updated = self.service.update_vehicle_status(
                vehicle_id=vehicle_id,
                new_status=new_status,
                current_user=current_user,
            )
            self.status_updated.emit(updated)
            self.load_vehicles()
        except Exception as exc:
            self.operation_failed.emit(f"خطا در تغییر وضعیت: {str(exc)}")
