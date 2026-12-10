"""پل فرم و فهرست به FleetService."""
from __future__ import annotations

from sqlalchemy.orm import Session

from src.modules.dg06_fleet_management.service import FleetService

_STATUS_FA = {
    "AVAILABLE": "آماده",
    "IN_TRANSIT": "در مسیر",
    "MAINTENANCE": "تعمیر",
    "INACTIVE": "غیرفعال",
}


class FleetViewModel:
    def __init__(self, session: Session) -> None:
        self.service = FleetService(session)

    def rows(self) -> list[dict]:
        result = []
        for row in self.service.list_vehicles():
            result.append({
                "id": row.id,
                "plate_number": row.plate_number or "",
                "transit_plate_tractor": row.transit_plate_tractor or "",
                "transit_plate_trailer": row.transit_plate_trailer or "",
                "brand": row.brand or "",
                "status": _STATUS_FA.get(row.status, row.status or ""),
                "form": self.service.to_form(row),
            })
        return result

    def save(self, payload: dict) -> None:
        self.service.save(payload)

    def delete(self, vehicle_id) -> None:
        self.service.delete(vehicle_id)
