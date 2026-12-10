"""خواندن و نوشتن dg06_fleet_vehicles. تراکنش را commit نمی‌کند."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.dg06_fleet_management.models import FleetVehicleModel

_FIELDS = (
    "plate_number",
    "transit_plate_tractor",
    "transit_plate_trailer",
    "equipment_code",
    "vehicle_type",
    "brand",
    "model",
    "model_year",
    "vin",
    "capacity_tons",
    "tare_weight_kg",
    "gross_weight_kg",
    "axle_count",
    "wheelbase_mm",
    "cargo_length_mm",
    "cargo_width_mm",
    "cargo_height_mm",
    "has_temperature_sensor",
    "status",
    "gps_device_id",
    "notes",
)


class FleetRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, vehicle_id) -> FleetVehicleModel | None:
        row = self.session.get(FleetVehicleModel, vehicle_id)
        if row is None or getattr(row, "is_deleted", False):
            return None
        return row

    def get_by_plate(self, plate_number: str) -> FleetVehicleModel | None:
        stmt = select(FleetVehicleModel).where(FleetVehicleModel.plate_number == plate_number)
        if hasattr(FleetVehicleModel, "is_deleted"):
            stmt = stmt.where(FleetVehicleModel.is_deleted.is_(False))
        return self.session.scalars(stmt).first()

    def get_by_vin(self, vin: str) -> FleetVehicleModel | None:
        stmt = select(FleetVehicleModel).where(FleetVehicleModel.vin == vin)
        if hasattr(FleetVehicleModel, "is_deleted"):
            stmt = stmt.where(FleetVehicleModel.is_deleted.is_(False))
        return self.session.scalars(stmt).first()

    def list_active(self) -> list[FleetVehicleModel]:
        stmt = select(FleetVehicleModel).order_by(FleetVehicleModel.plate_number)
        if hasattr(FleetVehicleModel, "is_deleted"):
            stmt = stmt.where(FleetVehicleModel.is_deleted.is_(False))
        return list(self.session.scalars(stmt).all())

    def add(self, payload: dict) -> FleetVehicleModel:
        row = FleetVehicleModel()
        self.apply(row, payload)
        self.session.add(row)
        self.session.flush()
        return row

    def apply(self, row: FleetVehicleModel, payload: dict) -> FleetVehicleModel:
        for name in _FIELDS:
            if name in payload:
                setattr(row, name, payload[name])
        self.session.flush()
        return row

    def soft_delete(self, vehicle_id) -> bool:
        row = self.get(vehicle_id)
        if row is None or not hasattr(row, "is_deleted"):
            return False
        row.is_deleted = True
        self.session.flush()
        return True
