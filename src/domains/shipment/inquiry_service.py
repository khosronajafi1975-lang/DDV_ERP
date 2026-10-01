"""
Service layer for shipment inquiry lifecycle, calculations, and validations.
Fully aligned with DDV_ERP Layered Architecture and UI requirements.
"""

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from src.domains.shipment.models import (
    InquiryCase,
    Dimension,
    InquiryQuoteLine,
    InquiryAttachment,
    Priority,
    TransportMode,
    Incoterms,
)


class InquiryValidationError(Exception):
    """Custom exception raised for inquiry domain validation errors."""
    pass


class InquiryService:
    """Core domain service for handling shipment inquiries."""

    DEFAULT_DIVISORS: Dict[TransportMode, float] = {
        TransportMode.AIR: 6000.0,
        TransportMode.SEA: 1000.0,
        TransportMode.ROAD: 3000.0,
        TransportMode.RAIL: 2500.0,
    }

    EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

    def __init__(self, repository: Any, file_storage_path: str = "./storage/inquiries"):
        self.repository = repository
        self.file_storage_path = file_storage_path
        if not os.path.exists(self.file_storage_path):
            os.makedirs(self.file_storage_path, exist_ok=True)

    def calculate_cbm(self, length_cm: float, width_cm: float, height_cm: float, quantity: int) -> float:
        """
        Calculates Cubic Meters (CBM) from dimensions in centimeters.
        Formula: (L * W * H / 1,000,000) * quantity
        """
        if length_cm < 0 or width_cm < 0 or height_cm < 0 or quantity < 0:
            raise InquiryValidationError("ابعاد و تعداد بسته نمی‌توانند مقادیر منفی باشند.")
        
        cbm = (Decimal(str(length_cm)) * Decimal(str(width_cm)) * Decimal(str(height_cm)) / Decimal("1000000")) * Decimal(str(quantity))
        return float(cbm.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP))

    def calculate_volumetric_weight(
        self,
        length_cm: float,
        width_cm: float,
        height_cm: float,
        quantity: int,
        transport_mode: TransportMode,
        custom_divisor: Optional[float] = None
    ) -> float:
        """
        Calculates volumetric weight in kilograms based on transport mode standard divisors.
        """
        if length_cm < 0 or width_cm < 0 or height_cm < 0 or quantity < 0:
            raise InquiryValidationError("ابعاد و تعداد بسته نمی‌توانند مقادیر منفی باشند.")

        divisor = Decimal(str(custom_divisor)) if custom_divisor else Decimal(str(self.DEFAULT_DIVISORS.get(transport_mode, 6000.0)))
        
        if divisor <= 0:
            raise InquiryValidationError("ضریب محاسبه وزن حجمی باید مقداری بزرگتر از صفر باشد.")

        volume_cm3 = Decimal(str(length_cm)) * Decimal(str(width_cm)) * Decimal(str(height_cm)) * Decimal(str(quantity))
        vol_weight = volume_cm3 / divisor
        return float(vol_weight.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))

    def calculate_chargeable_weight(self, gross_weight: float, volumetric_weight: float) -> float:
        """
        Returns the chargeable weight which is the higher value between gross and volumetric weight.
        """
        if gross_weight < 0 or volumetric_weight < 0:
            raise InquiryValidationError("وزن ناخالص و وزن حجمی نمی‌توانند منفی باشند.")
        return max(gross_weight, volumetric_weight)

    def aggregate_quote_lines(self, quote_lines_data: List[Dict[str, Any]]) -> Tuple[float, Optional[str]]:
        """
        Calculates the total amount for all active quote lines and ensures unified currency.
        """
        total = Decimal("0.0")
        active_currency: Optional[str] = None

        for line in quote_lines_data:
            if not line.get("is_active", True):
                continue

            line_currency = line.get("currency")
            line_amount = Decimal(str(line.get("amount", 0.0)))

            if line_amount < 0:
                raise InquiryValidationError("مبلغ ردیف قیمت‌گذاری نمی‌تواند منفی باشد.")

            if active_currency is None:
                active_currency = line_currency
            elif active_currency != line_currency:
                raise InquiryValidationError(
                    f"مغایرت ارز در اقلام هزینه: ارز ردیف ({line_currency}) با ارز مبنا ({active_currency}) یکسان نیست."
                )

            total += line_amount

        return float(total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)), active_currency

    def validate_inquiry_payload(self, data: Dict[str, Any]) -> None:
        """
        Performs thorough validation on the input payload before persisting.
        """
        if not data.get("customer_name") or not str(data["customer_name"]).strip():
            raise InquiryValidationError("وارد کردن نام مشتری الزامی است.")

        if not data.get("origin_country") or not str(data["origin_country"]).strip():
            raise InquiryValidationError("کشور مبدا الزامی است.")

        if not data.get("destination_country") or not str(data["destination_country"]).strip():
            raise InquiryValidationError("کشور مقصد الزامی است.")

        contact_email = data.get("contact_email")
        if contact_email and not self.EMAIL_REGEX.match(str(contact_email).strip()):
            raise InquiryValidationError("فرمت آدرس ایمیل وارد شده نامعتبر است.")

        if "transport_mode" not in data or data["transport_mode"] not in TransportMode:
            raise InquiryValidationError("روش حمل انتخاب شده معتبر نیست.")

        if "incoterms" not in data or data["incoterms"] not in Incoterms:
            raise InquiryValidationError("اینکوترمز انتخاب شده معتبر نیست.")

    def generate_inquiry_number(self) -> str:
        """
        Generates sequential format: INQ-YYYY-######
        """
        current_year = datetime.utcnow().year
        total_for_year = self.repository.count_by_year(current_year) + 1
        return f"INQ-{current_year}-{total_for_year:06d}"

    def create_inquiry(self, payload: Dict[str, Any]) -> InquiryCase:
        """
        Creates a complete inquiry record including dimensions, quote breakdown lines, and attachments.
        """
        data = payload.copy()
        self.validate_inquiry_payload(data)

        # Extract nested collections
        dimensions_data: List[Dict[str, Any]] = data.pop("dimensions", [])
        quote_lines_data: List[Dict[str, Any]] = data.pop("quote_lines", [])
        attachments_data: List[Dict[str, Any]] = data.pop("attachments", [])

        # Process Dimensions & Weight Computations
        total_cbm = 0.0
        total_volumetric_weight = 0.0
        transport_mode = data["transport_mode"]

        dimension_objects: List[Dimension] = []
        for dim in dimensions_data:
            length = float(dim.get("length", 0.0))
            width = float(dim.get("width", 0.0))
            height = float(dim.get("height", 0.0))
            quantity = int(dim.get("quantity", 1))

            cbm = self.calculate_cbm(length, width, height, quantity)
            vol_w = self.calculate_volumetric_weight(length, width, height, quantity, transport_mode)

            total_cbm += cbm
            total_volumetric_weight += vol_w

            dimension_objects.append(
                Dimension(
                    length=length,
                    width=width,
                    height=height,
                    quantity=quantity
                )
            )

        gross_weight = float(data.get("gross_weight", 0.0))
        chargeable_weight = self.calculate_chargeable_weight(gross_weight, total_volumetric_weight)

        # Process Quote Breakdown
        total_quote, quote_currency = self.aggregate_quote_lines(quote_lines_data)
        quote_line_objects: List[InquiryQuoteLine] = [
            InquiryQuoteLine(
                charge_name=line.get("charge_name", "Freight"),
                amount=float(line.get("amount", 0.0)),
                currency=line.get("currency", "USD"),
                is_active=line.get("is_active", True)
            )
            for line in quote_lines_data
        ]

        # Process Attachments
        attachment_objects: List[InquiryAttachment] = []
        for att in attachments_data:
            attachment_objects.append(
                InquiryAttachment(
                    filename=att.get("filename", "document"),
                    file_path=att.get("file_path", ""),
                    upload_date=datetime.utcnow()
                )
            )

        # Assemble and persist
        inquiry_number = self.generate_inquiry_number()
        new_inquiry = InquiryCase(
            inquiry_number=inquiry_number,
            created_at=datetime.utcnow(),
            cargo_readiness_date=data.get("cargo_readiness_date"),
            priority=data.get("priority", Priority.MEDIUM),
            customer_name=data["customer_name"].strip(),
            contact_person=data.get("contact_person"),
            contact_phone=data.get("contact_phone"),
            business_field=data.get("business_field"),
            origin_country=data["origin_country"].strip(),
            origin_city=data.get("origin_city", "").strip(),
            destination_country=data["destination_country"].strip(),
            incoterms=data["incoterms"],
            transport_mode=transport_mode,
            is_customs_clearance=data.get("is_customs_clearance", False),
            is_pickup_service=data.get("is_pickup_service", False),
            is_insurance_required=data.get("is_insurance_required", False),
            is_hazardous=data.get("is_hazardous", False),
            is_stackable=data.get("is_stackable", True),
            gross_weight=gross_weight,
            net_weight=float(data.get("net_weight", 0.0)),
            chargeable_weight=chargeable_weight,
            dimensions=dimension_objects,
            quote_lines=quote_line_objects,
            attachments=attachment_objects
        )

        return self.repository.create(new_inquiry)

    def update_inquiry(self, inquiry_id: int, payload: Dict[str, Any]) -> InquiryCase:
        """
        Updates inquiry entity and recalculates weights and quote lines if updated.
        """
        existing = self.repository.get(inquiry_id)
        if not existing:
            raise InquiryValidationError(f"استعلام با شناسه {inquiry_id} یافت نشد.")

        data = payload.copy()
        if "dimensions" in data:
            dimensions_data = data.pop("dimensions")
            transport_mode = data.get("transport_mode", existing.transport_mode)
            total_volumetric_weight = sum(
                self.calculate_volumetric_weight(
                    float(d.get("length", 0.0)),
                    float(d.get("width", 0.0)),
                    float(d.get("height", 0.0)),
                    int(d.get("quantity", 1)),
                    transport_mode
                )
                for d in dimensions_data
            )
            gross_weight = float(data.get("gross_weight", existing.gross_weight))
            data["chargeable_weight"] = self.calculate_chargeable_weight(gross_weight, total_volumetric_weight)

        return self.repository.update(inquiry_id, data)

    def get_inquiry(self, inquiry_id: int) -> Optional[InquiryCase]:
        """Fetches inquiry case by primary key."""
        return self.repository.get(inquiry_id)
