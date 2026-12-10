"""قواعد ثبت وسیله. یک تراکنش برای ذخیره یا حذف."""
from __future__ import annotations

from sqlalchemy.orm import Session

from src.modules.dg06_fleet_management.models import FleetVehicleModel
from src.modules.dg06_fleet_management.repository import FleetRepository

_STATUSES = {"AVAILABLE", "IN_TRANSIT", "MAINTENANCE", "INACTIVE"}
_OPTIONAL_TEXT = (
    "transit_plate_tractor",
    "transit_plate_trailer",
    "equipment_code",
    "vehicle_type",
    "brand",
    "model",
    "vin",
    "gps_device_id",
    "notes",
)


def _blank(value) -> str:
    return "" if value is None else str(value).strip()


class FleetService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = FleetRepository(session)

    def list_vehicles(self) -> list[FleetVehicleModel]:
        return self.repository.list_active()

    def to_form(self, row: FleetVehicleModel) -> dict:
        payload = {"id": row.id}
        for name in (
            "plate_number", "transit_plate_tractor", "transit_plate_trailer",
            "equipment_code", "vehicle_type", "brand", "model", "model_year",
            "vin", "capacity_tons", "tare_weight_kg", "gross_weight_kg",
            "axle_count", "wheelbase_mm", "cargo_length_mm", "cargo_width_mm",
            "cargo_height_mm", "has_temperature_sensor", "status", "gps_device_id", "notes",
        ):
            payload[name] = getattr(row, name)
        return payload

    def save(self, payload: dict) -> FleetVehicleModel:
        data = self._normalize(payload)
        vehicle_id = payload.get("id")
        current = self.repository.get(vehicle_id) if vehicle_id else None
        if vehicle_id and current is None:
            raise ValueError("وسیله پیدا نشد.")
        other = self.repository.get_by_plate(data["plate_number"])
        if other is not None and (current is None or other.id != current.id):
            raise ValueError("این پلاک داخلی قبلاً ثبت شده است.")
        if data["vin"]:
            other_vin = self.repository.get_by_vin(data["vin"])
            if other_vin is not None and (current is None or other_vin.id != current.id):
                raise ValueError("این VIN قبلاً ثبت شده است.")
        if data["gps_device_id"]:
            for row in self.repository.list_active():
                if row.gps_device_id == data["gps_device_id"] and (current is None or row.id != current.id):
                    raise ValueError("این شناسه GPS قبلاً ثبت شده است.")
        if current is None:
            saved = self.repository.add(data)
        else:
            saved = self.repository.apply(current, data)
        self.session.commit()
        return saved

    def delete(self, vehicle_id) -> None:
        if not self.repository.soft_delete(vehicle_id):
            raise ValueError("وسیله پیدا نشد.")
        self.session.commit()

    def _normalize(self, payload: dict) -> dict:
        plate = _blank(payload.get("plate_number"))
        if not plate:
            raise ValueError("پلاک داخلی الزامی است.")
        vehicle_type = _blank(payload.get("vehicle_type"))
        if not vehicle_type:
            raise ValueError("نوع خودرو الزامی است.")
        vin = _blank(payload.get("vin")).upper()
        if vin and len(vin) != 17:
            raise ValueError("VIN باید ۱۷ نویسه باشد یا خالی بماند.")
        status = _blank(payload.get("status")) or "AVAILABLE"
        if status not in _STATUSES:
            raise ValueError("وضعیت نامعتبر است.")
        data = {
            "plate_number": plate,
            "model_year": payload.get("model_year"),
            "capacity_tons": payload.get("capacity_tons"),
            "tare_weight_kg": payload.get("tare_weight_kg"),
            "gross_weight_kg": payload.get("gross_weight_kg"),
            "axle_count": payload.get("axle_count"),
            "wheelbase_mm": payload.get("wheelbase_mm"),
            "cargo_length_mm": payload.get("cargo_length_mm"),
            "cargo_width_mm": payload.get("cargo_width_mm"),
            "cargo_height_mm": payload.get("cargo_height_mm"),
            "has_temperature_sensor": bool(payload.get("has_temperature_sensor")),
            "status": status,
        }
        for name in _OPTIONAL_TEXT:
            if name == "vin":
                data[name] = vin or None
                continue
            text = _blank(payload.get(name))
            data[name] = text or None
        return data
