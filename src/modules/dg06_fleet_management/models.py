"""DG06 — مدل ناوگان. هم‌تراز با DriverModel در DG07."""

from __future__ import annotations

from typing import Optional

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import EntityBase


class FleetVehicleModel(EntityBase):
    """وسیلهٔ نقلیهٔ عملیاتی. شناسه، نسخه و ممیزی از EntityBase می‌آید."""

    __tablename__ = "dg06_fleet_vehicles"

    plate_number: Mapped[str] = mapped_column(
        sa.String(32), nullable=False, unique=True, index=True
    )
    transit_plate_tractor: Mapped[Optional[str]] = mapped_column(
        sa.String(32),
        nullable=True,
        comment="پلاک ترانزیت کشنده؛ جدا از پلاک داخلی",
    )
    transit_plate_trailer: Mapped[Optional[str]] = mapped_column(
        sa.String(32),
        nullable=True,
        comment="پلاک ترانزیت تریلر",
    )
    equipment_code: Mapped[Optional[str]] = mapped_column(
        sa.String(8),
        nullable=True,
        index=True,
        comment="کد نوع تجهیزات از masterdata.md_equipment_types.code؛ بدون کلید خارجی",
    )
    vehicle_type: Mapped[Optional[str]] = mapped_column(sa.String(64), nullable=True)
    brand: Mapped[Optional[str]] = mapped_column(sa.String(64), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(sa.String(64), nullable=True)
    model_year: Mapped[Optional[int]] = mapped_column(sa.Integer, nullable=True)
    vin: Mapped[Optional[str]] = mapped_column(sa.String(17), nullable=True, unique=True)

    capacity_tons: Mapped[Optional[float]] = mapped_column(sa.Float, nullable=True)
    tare_weight_kg: Mapped[Optional[int]] = mapped_column(
        sa.Integer, nullable=True, comment="وزن خالی، کیلوگرم"
    )
    gross_weight_kg: Mapped[Optional[int]] = mapped_column(
        sa.Integer, nullable=True, comment="وزن ناخالص مجاز، کیلوگرم"
    )
    axle_count: Mapped[Optional[int]] = mapped_column(sa.Integer, nullable=True)
    wheelbase_mm: Mapped[Optional[int]] = mapped_column(
        sa.Integer, nullable=True, comment="فاصلهٔ محوری، میلی‌متر"
    )
    cargo_length_mm: Mapped[Optional[int]] = mapped_column(sa.Integer, nullable=True)
    cargo_width_mm: Mapped[Optional[int]] = mapped_column(sa.Integer, nullable=True)
    cargo_height_mm: Mapped[Optional[int]] = mapped_column(sa.Integer, nullable=True)
    has_temperature_sensor: Mapped[bool] = mapped_column(
        sa.Boolean, nullable=False, server_default=sa.false(), default=False
    )

    status: Mapped[str] = mapped_column(
        sa.String(32), nullable=False, server_default="AVAILABLE", default="AVAILABLE"
    )
    gps_device_id: Mapped[Optional[str]] = mapped_column(
        sa.String(64), nullable=True, unique=True
    )
    notes: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)

    def __repr__(self) -> str:
        return f"FleetVehicleModel(plate={self.plate_number!r})"
