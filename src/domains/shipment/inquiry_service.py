"""Logistics shipment inquiry calculation and domain service."""
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Any, Union, Optional
from src.domains.shipment.models import InquiryCase, InquiryCargoDimension, InquiryQuoteLine


class InquiryValidationError(Exception):
    pass


class InquiryService:
    def __init__(self, session_or_repo=None) -> None:
        self.repo = session_or_repo

    @staticmethod
    def calculate_cbm(length_cm: float, width_cm: float, height_cm: float, qty: int = 1) -> Decimal:
        l = Decimal(str(length_cm))
        w = Decimal(str(width_cm))
        h = Decimal(str(height_cm))
        q = Decimal(str(qty))
        val = (l * w * h * q) / Decimal("1000000")
        return val.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)

    @staticmethod
    def calculate_volumetric_weight(
        dims_or_l: Union[List[Dict[str, Any]], float],
        width_cm_or_mode: Optional[Union[float, str]] = None,
        height_cm: Optional[float] = None,
        qty: int = 1,
        mode: str = "AIR"
    ) -> Decimal:
        if isinstance(dims_or_l, list):
            if not dims_or_l:
                raise InquiryValidationError("ابعاد نمی‌تواند خالی باشد.")
            current_mode = width_cm_or_mode if isinstance(width_cm_or_mode, str) else mode
            divisor = Decimal("6000") if str(current_mode).upper() == "AIR" else Decimal("3000")
            total = Decimal("0.0")
            for d in dims_or_l:
                l = Decimal(str(d["length_cm"]))
                w = Decimal(str(d["width_cm"]))
                h = Decimal(str(d["height_cm"]))
                q = Decimal(str(d.get("qty", 1)))
                total += (l * w * h * q) / divisor
            return total.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
        else:
            divisor = Decimal("6000") if str(mode).upper() == "AIR" else Decimal("3000")
            l = Decimal(str(dims_or_l))
            w = Decimal(str(width_cm_or_mode))
            h = Decimal(str(height_cm))
            q = Decimal(str(qty))
            total = (l * w * h * q) / divisor
            return total.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)

    @staticmethod
    def chargeable_weight(gross_weight: float, volumetric_weight: float) -> Decimal:
        return Decimal(str(max(float(gross_weight), float(volumetric_weight))))

    def create_inquiry(self, payload: Dict[str, Any]) -> InquiryCase:
        customer_name = payload.get("customer_name")
        if not customer_name:
            raise InquiryValidationError("نام مشتری الزامی است.")

        dims_list = payload.get("dimensions", [])
        cbm_total = Decimal("0.0")
        for d in dims_list:
            cbm_total += self.calculate_cbm(d["length_cm"], d["width_cm"], d["height_cm"], d.get("qty", 1))

        vol_wt = self.calculate_volumetric_weight(dims_list, payload.get("transport_mode", "AIR")) if dims_list else Decimal("0.0")
        gross = Decimal(str(payload.get("gross_weight", 0.0)))
        chg_wt = max(gross, vol_wt)

        quotes = payload.get("quote_lines", [])
        quote_total = Decimal(str(sum(q.get("amount", 0) for q in quotes)))

        case = InquiryCase(
            inquiry_no="INQ-2026-000001",
            customer_name=customer_name,
            transport_mode=payload.get("transport_mode", "air"),
            cbm_total=float(cbm_total),
            volumetric_weight=float(vol_wt),
            chargeable_weight=float(chg_wt),
            quote_total=float(quote_total),
        )

        for d in dims_list:
            case.dimensions.append(InquiryCargoDimension(
                length_cm=Decimal(str(d["length_cm"])),
                width_cm=Decimal(str(d["width_cm"])),
                height_cm=Decimal(str(d["height_cm"])),
                qty=d.get("qty", 1),
            ))

        for q in quotes:
            case.quote_lines.append(InquiryQuoteLine(
                charge_key=q.get("charge_key", "freight"),
                charge_name_fa=q.get("charge_name_fa", ""),
                amount=Decimal(str(q.get("amount", 0))),
            ))

        if self.repo and hasattr(self.repo, "transaction"):
            with self.repo.transaction() as s:
                s.add(case)
                s.flush()

        return case
