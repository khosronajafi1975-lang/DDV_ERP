"""سرویس DG-01 — عملیات واقعی پروندهٔ حمل.

پیش از این، این سرویس یک دیکشنری ثابت از مشتریان در حافظه داشت و
``save_shipment`` همیشه شمارهٔ ساختگی «SF-1404-00387» برمی‌گرداند؛ یعنی
سامانه «موفقیت ساختگی» گزارش می‌کرد. اکنون:

* جستجوی مشتری از جدول واقعی ``crm_customers`` و از راه تنها پیاده‌سازی
  :class:`src.infrastructure.repositories.crm_repository.SqlCustomerRepository`
  انجام می‌شود،
* ذخیرهٔ پرونده از راه :class:`src.modules.dg01_shipment.repository.
  ShipmentCaseRepository` انجام می‌شود و شمارهٔ پرونده از توالی واقعی
  ``masterdata.md_document_sequences`` با قفل تراکنشی تخصیص می‌یابد،
* خطاهای واقعی پایگاه داده به کاربر نمایش داده می‌شوند، نه پیام موفقیت جعلی.

پیش‌نیاز عملیاتی: در ``masterdata.md_document_sequences`` باید ردیفی با
``document_type = 'SHIPMENT_FILE'`` و ``is_active = true`` وجود داشته باشد.
"""

from __future__ import annotations

import logging
from typing import Any

from .repository import ShipmentCaseRepository, ShipmentCaseRepositoryError

logger = logging.getLogger("DDV_ERP.Modules.DG01.Service")

__all__ = ["ShipmentService", "ShipmentServiceError"]


class ShipmentServiceError(RuntimeError):
    """خطای عملیاتی قابل‌نمایش به کاربر در سرویس پروندهٔ حمل."""


class ShipmentService:
    """سرویس عملیاتی پروندهٔ حمل — بدون هیچ دادهٔ ساختگی."""

    def __init__(
        self,
        session_factory=None,
        repository: ShipmentCaseRepository | None = None,
    ) -> None:
        """
        Parameters
        ----------
        session_factory:
            کارخانهٔ نشست SQLAlchemy (برای تست‌ها). اگر ``None`` باشد، نشست
            پیش‌فرض لایهٔ زیرساخت استفاده می‌شود.
        repository:
            مرز ذخیره‌سازی پروندهٔ حمل. اگر ``None`` باشد، ساخته می‌شود.
        """
        self._repository = repository or ShipmentCaseRepository(session_factory)

    # ------------------------------------------------------------------
    # خواندن
    # ------------------------------------------------------------------
    def get_customer_by_code(self, code: str) -> dict[str, str] | None:
        """جستجوی مشتری بر اساس کد در پایگاه دادهٔ واقعی.

        Returns
        -------
        dict[str, str] | None
            دیکشنری ``code``/``name``/``owner`` یا ``None`` اگر مشتری یافت
            نشد.
        """
        normalized = (code or "").strip()
        if not normalized:
            return None

        from src.infrastructure.repositories.crm_repository import SqlCustomerRepository

        with self._repository.session_scope() as session:
            repository = SqlCustomerRepository(session)
            customer = None
            for candidate in (normalized, normalized.upper()):
                customer = repository.get_by_code(candidate)
                if customer is not None:
                    break
            if customer is None:
                return None
            return {
                "code": customer.customer_code,
                "name": customer.name or "",
                "owner": customer.company_name or customer.name or "",
            }

    # ------------------------------------------------------------------
    # محاسبه (فرمول‌های استاندارد، نه دادهٔ ساختگی)
    # ------------------------------------------------------------------
    @staticmethod
    def calculate_cbm(length: float, width: float, height: float, count: int) -> tuple[float, float, float, float]:
        """محاسبهٔ CBM و اوزان حجمی استاندارد IATA.

        Returns
        -------
        tuple
            ``(cbm_unit, cbm_total, volumetric_weight_air, volumetric_weight_road)``
        """
        unit_cbm = (length * width * height) / 1_000_000.0
        total_cbm = unit_cbm * count
        # وزن حجمی هوایی طبق استاندارد ۱ CBM = ۱۶۶٫۶۷ کیلوگرم (تقسیم بر ۶۰۰۰)
        vol_weight_air = ((length * width * height) / 6000.0) * count
        # وزن حجمی زمینی طبق استاندارد ۱ CBM = ۳۳۳٫۳۳ کیلوگرم
        vol_weight_road = total_cbm * 333.33
        return (
            round(unit_cbm, 4),
            round(total_cbm, 4),
            round(vol_weight_air, 2),
            round(vol_weight_road, 2),
        )

    # ------------------------------------------------------------------
    # نوشتن
    # ------------------------------------------------------------------
    def save_shipment(self, data: dict[str, Any]) -> dict[str, str]:
        """ذخیرهٔ واقعی پروندهٔ حمل در پایگاه داده.

        Parameters
        ----------
        data:
            داده‌های فرم پرونده؛ کلیدهای مورد انتظار متناظر با ستون‌های
            جدول ``dg01_shipment_cases`` هستند.

        Returns
        -------
        dict[str, str]
            کلیدهای ``success``، ``message`` و ``file_no`` (شمارهٔ واقعی پرونده).

        Raises
        ------
        ShipmentServiceError
            اگر دادهٔ ورودی ناقص باشد یا پایگاه داده خطا بدهد.
        """
        customer_name = (data.get("customer_name") or "").strip()
        if not customer_name:
            raise ShipmentServiceError("نام مشتری تعیین نشده است.")

        try:
            file_number = self._repository.save_case(data)
        except ShipmentCaseRepositoryError as exc:
            raise ShipmentServiceError(str(exc)) from exc
        except Exception as exc:  # noqa: BLE001 - خطای واقعی باید دیده شود
            logger.exception("خطای غیرمنتظره هنگام ذخیرهٔ پروندهٔ حمل.")
            raise ShipmentServiceError(f"ذخیرهٔ پرونده در پایگاه داده ناموفق بود: {exc}") from exc

        return {
            "success": True,
            "message": f"پروندهٔ حمل با شمارهٔ {file_number} با موفقیت ثبت شد.",
            "file_no": file_number,
        }
