from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, List, Optional
from src.domains.shipment.models import (
    InquiryCase,
    Dimension,
    InquiryQuoteLine,
    InquiryAttachment
)

class InquiryValidationError(Exception):
    pass

class InquiryService:
    DIVISORS = {
        "air": 6000,
        "sea": 1000,
        "road": 3000,
        "rail": 2500
    }

    def __init__(self, repository):
        self.repo = repository

    def calculate_cbm(self, length: float, width: float, height: float, quantity: int = 1) -> Decimal:
        cbm_val = (Decimal(str(length)) * Decimal(str(width)) * Decimal(str(height)) * Decimal(str(quantity))) / Decimal("1000000")
        return cbm_val.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)

    def calculate_volumetric_weight(self, dimensions: List[Dict[str, Any]], transport_mode: str = "air") -> Decimal:
        if not dimensions:
            raise InquiryValidationError("لیست ابعاد نمی‌تواند خالی باشد.")
        
        mode = transport_mode.lower()
        divisor = Decimal(str(self.DIVISORS.get(mode, 6000)))
        total_vol_weight = Decimal("0")

        for d in dimensions:
            l = Decimal(str(d.get("length_cm", d.get("length", 0))))
            w = Decimal(str(d.get("width_cm", d.get("width", 0))))
            h = Decimal(str(d.get("height_cm", d.get("height", 0))))
            qty = Decimal(str(d.get("qty", d.get("quantity", 1))))
            vol_w = (l * w * h * qty) / divisor
            total_vol_weight += vol_w

        return total_vol_weight.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)

    def calculate_chargeable_weight(self, gross_weight: float, volumetric_weight: float) -> float:
        return max(float(gross_weight), float(volumetric_weight))

    def chargeable_weight(self, gross_weight: float, volumetric_weight: float) -> float:
        return self.calculate_chargeable_weight(gross_weight, volumetric_weight)

    def validate_inquiry_payload(self, data: Dict[str, Any]) -> None:
        if not data.get("customer_name") or not str(data["customer_name"]).strip():
            raise InquiryValidationError("نام مشتری الزامی است.")

    def create_inquiry(self, data: Dict[str, Any]) -> InquiryCase:
        self.validate_inquiry_payload(data)

        transport_mode = data.get("transport_mode", "air").lower()
        gross_weight = float(data.get("gross_weight", 0.0))
        
        dims_data = data.get("dimensions", [])
        total_cbm = Decimal("0")
        vol_weight = Decimal("0")
        if dims_data:
            vol_weight = self.calculate_volumetric_weight(dims_data, transport_mode)
            for d in dims_data:
                total_cbm += self.calculate_cbm(
                    d.get("length_cm", d.get("length", 0)),
                    d.get("width_cm", d.get("width", 0)),
                    d.get("height_cm", d.get("height", 0)),
                    d.get("qty", d.get("quantity", 1))
                )

        chargeable = self.calculate_chargeable_weight(gross_weight, float(vol_weight))
        
        quotes_data = data.get("quote_lines", [])
        quote_total = sum(float(q.get("amount", 0.0)) for q in quotes_data)

        inquiry_no = data.get("inquiry_no", "INQ-2026-000001")

        case = InquiryCase(
            inquiry_no=inquiry_no,
            customer_name=data["customer_name"],
            transport_mode=transport_mode,
            gross_weight=gross_weight,
            cbm_total=float(total_cbm),
            volumetric_weight=float(vol_weight),
            chargeable_weight=chargeable,
            quote_total=quote_total,
            status=data.get("status", "draft")
        )

        for d in dims_data:
            case.dimensions.append(Dimension(
                length_cm=d.get("length_cm", d.get("length", 0)),
                width_cm=d.get("width_cm", d.get("width", 0)),
                height_cm=d.get("height_cm", d.get("height", 0)),
                qty=d.get("qty", d.get("quantity", 1))
            ))

        for q in quotes_data:
            case.quote_lines.append(InquiryQuoteLine(
                charge_key=q.get("charge_key", ""),
                charge_name_fa=q.get("charge_name_fa", ""),
                amount=float(q.get("amount", 0.0))
            ))

        return self.repo.create(case) if hasattr(self.repo, "create") else case
