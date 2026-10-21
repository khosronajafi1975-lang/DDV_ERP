"""مدل‌نمای DG-01 — واسط بین ویو و سرویس پروندهٔ حمل.

پیش از این، ``submit_record`` هر خطایی را به یک پیام موفقیت تبدیل می‌کرد چون
سرویس همیشه شمارهٔ ساختگی برمی‌گرداند. اکنون وضعیت واقعی ثبت (موفق/ناموفق)
و شمارهٔ واقعی پرونده به ویو برگردانده می‌شود.
"""

from __future__ import annotations

import logging
from typing import Any

from .service import ShipmentService, ShipmentServiceError

logger = logging.getLogger("DDV_ERP.Modules.DG01.ViewModel")

__all__ = ["ShipmentViewModel"]


class ShipmentViewModel:
    """مدل‌نمای فرم پروندهٔ حمل."""

    def __init__(self, service: ShipmentService | None = None) -> None:
        self.service = service or ShipmentService()

    def find_customer(self, code: str) -> dict[str, str] | None:
        """جستجوی مشتری در پایگاه دادهٔ واقعی."""
        try:
            return self.service.get_customer_by_code(code)
        except ShipmentServiceError as exc:
            logger.warning("جستجوی مشتری ناموفق بود: %s", exc)
            raise
        except Exception as exc:  # noqa: BLE001 - خطای واقعی باید به ویو برسد
            logger.exception("خطای غیرمنتظره در جستجوی مشتری.")
            raise ShipmentServiceError(f"جستجوی مشتری در پایگاه داده ناموفق بود: {exc}") from exc

    def calculate_row_metrics(
        self, length: float, width: float, height: float, count: int
    ) -> tuple[float, float, float, float]:
        """محاسبهٔ CBM و اوزان حجمی یک ردیف ابعاد."""
        return self.service.calculate_cbm(length, width, height, count)

    def submit_record(self, payload: dict[str, Any]) -> tuple[bool, str, str]:
        """ثبت پرونده.

        Returns
        -------
        tuple[bool, str, str]
            ``(success, message, file_number)`` — در صورت عدم موفقیت، شمارهٔ
            پرونده رشتهٔ خالی است.
        """
        try:
            result = self.service.save_shipment(payload)
        except ShipmentServiceError as exc:
            logger.warning("ثبت پروندهٔ حمل ناموفق بود: %s", exc)
            return False, str(exc), ""
        except Exception as exc:  # noqa: BLE001 - خطای واقعی باید دیده شود
            logger.exception("خطای غیرمنتظره در ثبت پروندهٔ حمل.")
            return False, f"خطای غیرمنتظره هنگام ثبت پرونده: {exc}", ""
        return True, result["message"], result.get("file_no", "")
