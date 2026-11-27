from __future__ import annotations

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select

from src.core.identifiers import GUID
from src.modules.dg06_fleet_management.models import FleetVehicleModel


class FleetRepository:
    """
    ریپازیتوری عملیات داده‌ای ناوگان حمل‌ونقل بر بستر SQLAlchemy 2.0.
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, vehicle_id: GUID) -> Optional[FleetVehicleModel]:
        return self.session.get(FleetVehicleModel, vehicle_id)

    def get_by_plate(self, plate_number: str) -> Optional[FleetVehicleModel]:
        stmt = select(FleetVehicleModel).where(FleetVehicleModel.plate_number == plate_number)
        return self.session.scalars(stmt).first()

    def list_all(self, skip: int = 0, limit: int = 100) -> List[FleetVehicleModel]:
        stmt = select(FleetVehicleModel).offset(skip).limit(limit)
        return list(self.session.scalars(stmt).all())

    def add(self, vehicle: FleetVehicleModel) -> FleetVehicleModel:
        self.session.add(vehicle)
        self.session.flush()
        return vehicle

    def update(self, vehicle: FleetVehicleModel) -> FleetVehicleModel:
        # مدیریت Version به صورت خودکار در لایه ORM / UnitOfWork مدیریت می‌شود
        self.session.add(vehicle)
        self.session.flush()
        return vehicle

    def delete(self, vehicle_id: GUID) -> bool:
        vehicle = self.get_by_id(vehicle_id)
        if vehicle:
            vehicle.is_deleted = True
            self.session.flush()
            return True
        return False
