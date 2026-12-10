from __future__ import annotations

from typing import Optional
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from src.core.identifiers import GUID
from src.infrastructure.database.base import EntityBase


class DriverModel(EntityBase):
    """راننده DG07. تاریخ‌ها تا وجود ستون date واقعی، رشته شمسی‌اند."""
    __tablename__ = "dg07_drivers"

    driver_code: Mapped[str] = mapped_column(sa.String(32), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(sa.String(200), nullable=False)
    national_id: Mapped[Optional[str]] = mapped_column(sa.String(10), unique=True, nullable=True)
    passport_no: Mapped[Optional[str]] = mapped_column(sa.String(20), nullable=True)
    passport_expires_on: Mapped[Optional[str]] = mapped_column(sa.String(16), nullable=True)
    # کد نوع تجهیزات از masterdata.md_equipment_types.code؛ بدون کلید خارجی.
    equipment_code: Mapped[Optional[str]] = mapped_column(sa.String(8), nullable=True)
    # گواهینامهٔ داخلی. ستون‌های قبلی همین معنی را حفظ می‌کنند.
    license_number: Mapped[Optional[str]] = mapped_column(sa.String(64), nullable=True)
    license_type: Mapped[Optional[str]] = mapped_column(sa.String(16), nullable=True)
    license_expires_on: Mapped[Optional[str]] = mapped_column(sa.String(16), nullable=True)
    intl_license_number: Mapped[Optional[str]] = mapped_column(sa.String(64), nullable=True)
    intl_license_expires_on: Mapped[Optional[str]] = mapped_column(sa.String(16), nullable=True)
    coverage: Mapped[str] = mapped_column(sa.String(16), nullable=False, default="تحت پوشش")
    coverage_company: Mapped[Optional[str]] = mapped_column(sa.String(200), nullable=True)
    is_owner: Mapped[bool] = mapped_column(sa.Boolean, nullable=False, default=False)
    is_vehicle_driver: Mapped[bool] = mapped_column(sa.Boolean, nullable=False, default=False)
    permit_smart: Mapped[bool] = mapped_column(sa.Boolean, nullable=False, default=False)
    permit_adr: Mapped[bool] = mapped_column(sa.Boolean, nullable=False, default=False)
    permit_cpc: Mapped[bool] = mapped_column(sa.Boolean, nullable=False, default=False)
    permit_idp: Mapped[bool] = mapped_column(sa.Boolean, nullable=False, default=False)
    permit_note: Mapped[Optional[str]] = mapped_column(sa.String(300), nullable=True)
    mobile: Mapped[Optional[str]] = mapped_column(sa.String(20), nullable=True)
    residence: Mapped[Optional[str]] = mapped_column(sa.String(120), nullable=True)
    status: Mapped[str] = mapped_column(sa.String(32), nullable=False, default="فعال")
    hired_on: Mapped[Optional[str]] = mapped_column(sa.String(16), nullable=True)
    attachment_title: Mapped[Optional[str]] = mapped_column(sa.String(200), nullable=True)
    attachment_path: Mapped[Optional[str]] = mapped_column(sa.String(400), nullable=True)
    photo_path: Mapped[Optional[str]] = mapped_column(sa.String(400), nullable=True)
    active_visas: Mapped[Optional[str]] = mapped_column(sa.Text(), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(sa.Text(), nullable=True)


class DriverVehicleLink(EntityBase):
    """تخصیص جاری راننده به ناوگان ثبت‌شده در dg06_fleet_vehicles. حذف نرم با is_deleted."""

    __tablename__ = "dg07_driver_vehicles"

    driver_id: Mapped[GUID] = mapped_column(
        GUID, sa.ForeignKey("dg07_drivers.id"), nullable=False, index=True,
    )
    vehicle_id: Mapped[GUID] = mapped_column(
        GUID, sa.ForeignKey("dg06_fleet_vehicles.id"), nullable=False, index=True,
    )
    is_primary: Mapped[bool] = mapped_column(sa.Boolean, nullable=False, default=False)
    assigned_from: Mapped[Optional[str]] = mapped_column(sa.String(16), nullable=True)
    assigned_to: Mapped[Optional[str]] = mapped_column(sa.String(16), nullable=True)
