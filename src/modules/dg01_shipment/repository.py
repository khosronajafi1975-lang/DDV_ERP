"""DG-01 — مرز ذخیره‌سازی جدول عملیاتی پروندهٔ حمل.

پیش از این، این فایل یک ``ShipmentRepository`` کوچک با پاسخ ساختگی
(«SH-1403-0828») بود. اکنون:

* کلاس با نام ``ShipmentCaseRepository`` است؛ چون نام ``ShipmentRepository``
  در :mod:`src.domains.shipment.repository` به‌عنوان مرز استاندارد کد رزرو
  شده است (قانون R2 — یک تعریف برای هر مفهوم)،
* ذخیره‌سازی واقعاً در جدول ``dg01_shipment_cases`` انجام می‌شود،
* شمارهٔ پرونده از توالی ``masterdata.md_document_sequences`` و با قفل
  تراکنشی تخصیص می‌یابد، بنابراین هرگز ساختگی نیست.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from sqlalchemy.orm import Session

logger = logging.getLogger("DDV_ERP.Modules.DG01.Repository")

__all__ = ["ShipmentCaseRepository", "ShipmentCaseRepositoryError"]


#: نوع سند در توالی شماره‌گذاری برای شمارهٔ پروندهٔ حمل.
SHIPMENT_FILE_DOCUMENT_TYPE = "SHIPMENT_FILE"


class ShipmentCaseRepositoryError(RuntimeError):
    """خطای ذخیره‌سازی پروندهٔ حمل (قابل‌نمایش به کاربر)."""


def _to_enum(value: Any, enum_cls: Any, default: Any) -> Any:
    """تبدیل مقدار فرم به عضو enum معتبر (با مقدار پیش‌فرض در صورت نامعتبر بودن)."""
    if value is None:
        return default
    if isinstance(value, enum_cls):
        return value
    try:
        return enum_cls(str(value).strip().upper())
    except ValueError:
        return default


class ShipmentCaseRepository:
    """مرز ذخیره‌سازی پروندهٔ حمل در جدول ``dg01_shipment_cases``."""

    def __init__(self, session_factory=None) -> None:
        """
        Parameters
        ----------
        session_factory:
            کارخانهٔ نشست SQLAlchemy. اگر ``None`` باشد، نشست پیش‌فرض لایهٔ
            زیرساخت استفاده می‌شود. تزریق این پارامتر برای تست‌ها لازم است.
        """
        self._session_factory = session_factory

    # ------------------------------------------------------------------
    # مدیریت نشست
    # ------------------------------------------------------------------
    @contextmanager
    def session_scope(self) -> Iterator[Session]:
        """نشست تراکنشی؛ در پایان commit و در خطا rollback می‌شود."""
        if self._session_factory is not None:
            session = self._session_factory()
            try:
                yield session
                session.commit()
            except Exception:
                session.rollback()
                raise
            finally:
                session.close()
            return

        from src.infrastructure.database.session import get_session

        with get_session() as session:
            yield session

    # ------------------------------------------------------------------
    # نوشتن
    # ------------------------------------------------------------------
    def save_case(self, case_data: dict[str, Any]) -> str:
        """ذخیرهٔ پروندهٔ حمل و بازگرداندن شمارهٔ واقعی آن.

        Parameters
        ----------
        case_data:
            داده‌های فرم پرونده (کلیدها متناظر با ستون‌های
            ``dg01_shipment_cases`` هستند).

        Returns
        -------
        str
            شمارهٔ پروندهٔ تخصیص‌یافته از توالی masterdata.

        Raises
        ------
        ShipmentCaseRepositoryError
            اگر تخصیص شماره یا درج رکورد ناموفق باشد.
        """
        from src.core.enums import ShipmentOperationType, ShipmentStatus
        from src.infrastructure.repositories.numbering_repository import (
            DocumentNumberGenerator,
        )
        from src.modules.dg01_shipment.models import ShipmentCase, ShipmentDimensionItem

        status = _to_enum(case_data.get("status"), ShipmentStatus, ShipmentStatus.DRAFT)
        operation_type = _to_enum(case_data.get("operation_type"), ShipmentOperationType, None)

        with self.session_scope() as session:
            try:
                file_number = DocumentNumberGenerator(session).next_number(SHIPMENT_FILE_DOCUMENT_TYPE)
            except Exception as exc:  # noqa: BLE001 - خطای واقعی باید دیده شود
                raise ShipmentCaseRepositoryError(f"تخصیص شمارهٔ پرونده ناموفق بود: {exc}") from exc

            case = ShipmentCase(
                file_number=file_number,
                inquiry_number=(case_data.get("inquiry_number") or None),
                assigned_user=(case_data.get("assigned_user") or None),
                creation_date=(case_data.get("creation_date") or None),
                customer_id=case_data.get("customer_id"),
                customer_name=case_data.get("customer_name") or None,
                cargo_owner=(case_data.get("cargo_owner") or None),
                operation_type=operation_type,
                transport_mode=(case_data.get("transport_mode") or None),
                shipping_term=(case_data.get("shipping_term") or None),
                vehicle_type=(case_data.get("vehicle_type") or None),
                incoterm=(case_data.get("incoterm") or None),
                status=status,
                commercial_name=(case_data.get("commercial_name") or None),
                goods_description_fa=(case_data.get("goods_description_fa") or None),
                goods_description_en=(case_data.get("goods_description_en") or None),
                hs_code=(case_data.get("hs_code") or None),
                approx_cbm=float(case_data.get("approx_cbm") or 0.0),
                package_type=(case_data.get("package_type") or None),
                imo_class=(case_data.get("imo_class") or None),
                net_weight=float(case_data.get("net_weight") or 0.0),
                unit_measure=float(case_data.get("unit_measure") or 0.0),
                currency=(case_data.get("currency") or "USD"),
                invoice_value=float(case_data.get("invoice_value") or 0.0),
                requires_license=bool(case_data.get("requires_license")),
                service_pickup=bool(case_data.get("service_pickup")),
                service_delivery=bool(case_data.get("service_delivery")),
                service_import_clearance=bool(case_data.get("service_import_clearance")),
                service_export_clearance=bool(case_data.get("service_export_clearance")),
                service_insurance=bool(case_data.get("service_insurance")),
                service_inspection=bool(case_data.get("service_inspection")),
                service_labeling=bool(case_data.get("service_labeling")),
                service_branding=bool(case_data.get("service_branding")),
                service_tir=bool(case_data.get("service_tir")),
                service_carnet=bool(case_data.get("service_carnet")),
                service_dangerous=bool(case_data.get("service_dangerous")),
                service_reefer=bool(case_data.get("service_reefer")),
                is_stackable=bool(case_data.get("is_stackable", True)),
                adr_imo_class=(case_data.get("adr_imo_class") or None),
                adr_packing_group=(case_data.get("adr_packing_group") or None),
                adr_technical_name=(case_data.get("adr_technical_name") or None),
                adr_un_number=(case_data.get("adr_un_number") or None),
                adr_proper_shipping_name=(case_data.get("adr_proper_shipping_name") or None),
                target_price=float(case_data.get("target_price") or 0.0),
                target_currency=(case_data.get("target_currency") or "USD"),
                price_source_desc=(case_data.get("price_source_desc") or None),
            )

            for item in case_data.get("dimensions") or []:
                case.dimensions.append(
                    ShipmentDimensionItem(
                        row_no=item.get("row_no"),
                        package_type=item.get("package_type"),
                        length_cm=float(item.get("length_cm") or 0.0),
                        width_cm=float(item.get("width_cm") or 0.0),
                        height_cm=float(item.get("height_cm") or 0.0),
                        quantity=int(item.get("quantity") or 0),
                        unit_name=item.get("unit_name") or "PCS",
                        unit_cbm=float(item.get("unit_cbm") or 0.0),
                        total_cbm=float(item.get("total_cbm") or 0.0),
                        volumetric_weight_air=float(item.get("volumetric_weight_air") or 0.0),
                        volumetric_weight_road=float(item.get("volumetric_weight_road") or 0.0),
                    )
                )

            session.add(case)
            try:
                session.flush()
            except Exception as exc:  # noqa: BLE001 - خطای واقعی DB
                raise ShipmentCaseRepositoryError(f"ذخیرهٔ پرونده در پایگاه داده ناموفق بود: {exc}") from exc

        return file_number
