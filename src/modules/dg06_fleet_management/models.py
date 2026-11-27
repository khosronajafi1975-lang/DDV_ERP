from __future__ import annotations

from typing import Optional
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import EntityBase


class FleetVehicleModel(EntityBase):
    """
    موجودیت پایگاه‌داده ناوگان حمل‌ونقل (DG06 Fleet Management)
    دارای شناسه UUIDv7 (از EntityBase)، کنترل همروندی (version) و رهگیری کامل (AuditMixin).
    """
    __tablename__ = "dg06_fleet_vehicles"

    plate_number: Mapped[str] = mapped_column(
        sa.String(32),
        unique=True,
        index=True,
        nullable=False,
        comment="شماره پلاک / شناسه یکتای ناوگان",
    )
    vehicle_type: Mapped[str] = mapped_column(
        sa.String(64),
        nullable=False,
        comment="نوع وسیله نقلیه (تریلی، کامیونت، یخچال‌دار و...)",
    )
    brand: Mapped[str] = mapped_column(
        sa.String(64),
        nullable=False,
        comment="برند سازنده (مانند ولوو، اسکانیا، مرسدس بنز)",
    )
    model: Mapped[str] = mapped_column(
        sa.String(64),
        nullable=False,
        comment="مدل یا تیپ خودرو",
    )
    model_year: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        comment="سال ساخت خودرو",
    )
    capacity_tons: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        comment="ظرفیت بارگیری به تن",
    )
    status: Mapped[str] = mapped_column(
        sa.String(32),
        default="AVAILABLE",
        nullable=False,
        comment="وضعیت فعلی ناوگان (AVAILABLE, IN_TRANSIT, MAINTENANCE, INACTIVE)",
    )
    gps_device_id: Mapped[Optional[str]] = mapped_column(
        sa.String(64),
        unique=True,
        nullable=True,
        comment="شناسه دستگاه ردیاب GPS متصل",
    )
    notes: Mapped[Optional[str]] = mapped_column(
        sa.Text,
        nullable=True,
        comment="توضیحات تکمیلی یا وضعیت فنی",
    )

    def __repr__(self) -> str:
        return f"<FleetVehicleModel(id={self.id}, plate='{self.plate_number}', type='{self.vehicle_type}', status='{self.status}')>"
