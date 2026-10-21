"""Logistics shipment inquiry calculation and domain service.

The service speaks the field vocabulary of :mod:`src.domains.shipment.models`:
``inquiry_number``, ``cargo_dimensions``, ``quantity`` and ``service_type``.
The business number is allocated from the real numbering sequence instead of
a hard-coded literal, and every inquiry is committed to the database.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from src.core.enums import InquiryStatus
from src.domains.shipment.models import (
    InquiryCargoDimension,
    InquiryCase,
    InquiryQuoteLine,
)
from src.domains.shipment.repository import INQUIRY_DOCUMENT_TYPE, ShipmentRepository

#: Divisor used for the air freight volumetric weight (IATA: 1 CBM = 166.67 kg).
AIR_VOLUMETRIC_DIVISOR = Decimal("6000")
#: Divisor used for the road freight volumetric weight (1 CBM = 333.33 kg).
ROAD_VOLUMETRIC_DIVISOR = Decimal("3000")


class InquiryValidationError(Exception):
    """Raised when an inquiry payload violates a domain invariant."""


class InquiryService:
    """Calculates and persists logistics inquiries."""

    def __init__(self, repo: ShipmentRepository) -> None:
        """Bind the service to a shipment repository."""
        self.repo = repo

    # ------------------------------------------------------------------
    # Pure calculations
    # ------------------------------------------------------------------
    @staticmethod
    def calculate_cbm(length_cm: float, width_cm: float, height_cm: float, qty: int = 1) -> Decimal:
        """Return the cubic volume of one package line in CBM."""
        length = Decimal(str(length_cm))
        width = Decimal(str(width_cm))
        height = Decimal(str(height_cm))
        quantity = Decimal(str(qty))
        value = (length * width * height * quantity) / Decimal("1000000")
        return value.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)

    @staticmethod
    def calculate_volumetric_weight(
        dims_or_l: list[dict[str, Any]] | float,
        width_cm_or_mode: float | str | None = None,
        height_cm: float | None = None,
        qty: int = 1,
        mode: str = "AIR",
    ) -> Decimal:
        """Return the volumetric weight of a cargo description.

        The air divisor is ``6000`` (1 CBM = 166.67 kg) and the road divisor is
        ``3000`` (1 CBM = 333.33 kg).
        """
        if isinstance(dims_or_l, list):
            if not dims_or_l:
                raise InquiryValidationError("ابعاد نمی‌تواند خالی باشد.")
            current_mode = width_cm_or_mode if isinstance(width_cm_or_mode, str) else mode
            divisor = AIR_VOLUMETRIC_DIVISOR if str(current_mode).upper() == "AIR" else ROAD_VOLUMETRIC_DIVISOR
            total = Decimal("0.0")
            for dimension in dims_or_l:
                length = Decimal(str(dimension["length_cm"]))
                width = Decimal(str(dimension["width_cm"]))
                height = Decimal(str(dimension["height_cm"]))
                quantity = Decimal(str(dimension.get("qty", 1)))
                total += (length * width * height * quantity) / divisor
            return total.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)

        divisor = AIR_VOLUMETRIC_DIVISOR if str(mode).upper() == "AIR" else ROAD_VOLUMETRIC_DIVISOR
        length = Decimal(str(dims_or_l))
        width = Decimal(str(width_cm_or_mode))
        height = Decimal(str(height_cm))
        quantity = Decimal(str(qty))
        total = (length * width * height * quantity) / divisor
        return total.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)

    @staticmethod
    def chargeable_weight(gross_weight: float, volumetric_weight: float) -> Decimal:
        """Return the greater of the gross and the volumetric weight."""
        return Decimal(str(max(float(gross_weight), float(volumetric_weight))))

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    @staticmethod
    def _to_status(value: Any) -> InquiryStatus:
        """Coerce a payload value into a valid :class:`InquiryStatus`."""
        if value is None:
            return InquiryStatus.DRAFT
        if isinstance(value, InquiryStatus):
            return value
        try:
            return InquiryStatus(str(value).strip().upper())
        except ValueError as exc:
            raise InquiryValidationError(f"وضعیت استعلام «{value}» معتبر نیست.") from exc

    def create_inquiry(self, payload: dict[str, Any]) -> InquiryCase:
        """Create, calculate and persist an inquiry case."""
        customer_name = payload.get("customer_name")
        if not customer_name:
            raise InquiryValidationError("نام مشتری الزامی است.")

        dimensions = payload.get("dimensions", []) or []
        cbm_total = Decimal("0.0")
        for dimension in dimensions:
            cbm_total += self.calculate_cbm(
                dimension["length_cm"],
                dimension["width_cm"],
                dimension["height_cm"],
                dimension.get("qty", 1),
            )

        transport_mode = payload.get("transport_mode", "air")
        volumetric_weight = (
            self.calculate_volumetric_weight(dimensions, transport_mode) if dimensions else Decimal("0.0")
        )
        gross_weight = Decimal(str(payload.get("gross_weight", 0.0)))
        chargeable = max(gross_weight, volumetric_weight)

        quotes = payload.get("quote_lines", []) or []
        quote_total = Decimal(str(sum(Decimal(str(q.get("amount", 0))) for q in quotes)))

        case = InquiryCase(
            customer_id=payload.get("customer_id"),
            customer_name=customer_name,
            status=self._to_status(payload.get("status")),
            transport_mode=transport_mode,
            cargo_type=payload.get("cargo_type"),
            origin_country=payload.get("origin_country"),
            origin_city=payload.get("origin_city"),
            destination_country=payload.get("destination_country"),
            destination_city=payload.get("destination_city"),
            incoterm=payload.get("incoterm"),
            total_weight_kg=float(gross_weight),
            total_volume_cbm=float(cbm_total),
            volumetric_weight=float(volumetric_weight),
            chargeable_weight=float(chargeable),
            quote_total=float(quote_total),
            target_price=payload.get("target_price"),
            currency=payload.get("currency", "USD"),
            notes=payload.get("notes"),
        )

        for dimension in dimensions:
            case.cargo_dimensions.append(
                InquiryCargoDimension(
                    package_type=dimension.get("package_type"),
                    quantity=dimension.get("qty", 1),
                    length_cm=float(dimension["length_cm"]),
                    width_cm=float(dimension["width_cm"]),
                    height_cm=float(dimension["height_cm"]),
                    gross_weight_kg=float(dimension.get("gross_weight", 0.0)),
                    is_stackable=bool(dimension.get("is_stackable", False)),
                )
            )

        for quote in quotes:
            case.quote_lines.append(
                InquiryQuoteLine(
                    service_type=quote.get("charge_key", quote.get("service_type", "freight")),
                    currency=quote.get("currency", case.currency),
                    buy_rate=Decimal(str(quote.get("buy_rate", 0))),
                    sell_rate=Decimal(str(quote.get("amount", quote.get("sell_rate", 0)))),
                    carrier_agent=quote.get("carrier_agent"),
                    remarks=quote.get("charge_name_fa", quote.get("remarks")),
                )
            )

        return self.repo.create(case, document_type=INQUIRY_DOCUMENT_TYPE)


__all__ = [
    "AIR_VOLUMETRIC_DIVISOR",
    "ROAD_VOLUMETRIC_DIVISOR",
    "InquiryService",
    "InquiryValidationError",
]
