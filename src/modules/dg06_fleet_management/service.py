from __future__ import annotations

from typing import List, Optional
from sqlalchemy.orm import Session

from src.core.identifiers import GUID
from src.modules.dg06_fleet_management.models import FleetVehicleModel
from src.modules.dg06_fleet_management.repository import FleetRepository


class FleetService:
    """
    سرویس مدیریت ناوگان (قواعد تجاری، اعتبارسنجی‌ها و تراکنش‌ها).
    """

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = FleetRepository(session)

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
        current_user: str = "system",
    ) -> FleetVehicleModel:
        # بررسی تکراری نبودن شماره پلاک
        existing = self.repository.get_by_plate(plate_number)
        if existing:
            raise ValueError(f"خودرویی با شماره پلاک {plate_number} از پیش در سیستم ثبت شده است.")

        vehicle = FleetVehicleModel(
            plate_number=plate_number,
            vehicle_type=vehicle_type,
            brand=brand,
            model=model,
            model_year=model_year,
            capacity_tons=capacity_tons,
            status="AVAILABLE",
            gps_device_id=gps_device_id,
            notes=notes,
            created_by=current_user,
            updated_by=current_user,
        )
        saved_vehicle = self.repository.add(vehicle)
        self.session.commit()
        return saved_vehicle

    def get_vehicle(self, vehicle_id: GUID) -> Optional[FleetVehicleModel]:
        return self.repository.get_by_id(vehicle_id)

    def list_vehicles(self, skip: int = 0, limit: int = 100) -> List[FleetVehicleModel]:
        return self.repository.list_all(skip, limit)

    def update_vehicle_status(
        self,
        vehicle_id: GUID,
        new_status: str,
        current_user: str = "system",
    ) -> FleetVehicleModel:
        vehicle = self.repository.get_by_id(vehicle_id)
        if not vehicle:
            raise LookupError(f"شناسه ناوگان {vehicle_id} یافت نشد.")

        vehicle.status = new_status
        vehicle.updated_by = current_user
        updated = self.repository.update(vehicle)
        self.session.commit()
        return updated
