"""
Inquiry Form ViewModel (MVVM Architecture)
Coordinates InquiryCreateView with InquiryService.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from PySide6.QtCore import QObject, Signal

logger = logging.getLogger("DDV_ERP.Presentation.InquiryVM")


class InquiryFormViewModel(QObject):
    """
    ViewModel managing state, validations, and calculations for the Inquiry form.
    """

    # Signals expected by InquiryCreateView
    calculations_updated = Signal(dict)
    submission_success = Signal(str)
    submission_failed = Signal(str)

    def __init__(self, inquiry_service: Any = None, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

        if inquiry_service is None:
            inquiry_service = self._init_default_service()

        self.inquiry_service = inquiry_service

        # State storage
        self.transport_mode: str = "جاده‌ای"
        self.gross_weight: float = 0.0
        self.dimensions: List[Dict[str, float]] = []
        self.attachments: List[Dict[str, str]] = []

    def _init_default_service(self) -> Any:
        """
        Initializes InquiryService wired with ShipmentRepository and SessionFactory.
        Falls back to None if DB is unavailable.
        """
        try:
            from src.domains.shipment.inquiry_service import InquiryService
            from src.domains.shipment.repository import ShipmentRepository
            from src.infrastructure.database.session import DatabaseSessionManager

            session_manager = DatabaseSessionManager()
            repo = ShipmentRepository(session_factory=session_manager.session_factory)
            service = InquiryService(repository=repo)
            logger.info("InquiryService successfully wired with ShipmentRepository.")
            return service
        except Exception as exc:
            logger.warning("Could not instantiate database InquiryService (%s). Using fallback mode.", exc)
            return None

    def set_transport_mode(self, mode: str) -> None:
        """Sets selected transport mode and recalculates weights."""
        self.transport_mode = mode
        self._recalculate()

    def set_gross_weight(self, weight: float) -> None:
        """Sets cargo gross weight."""
        self.gross_weight = max(0.0, float(weight))
        self._recalculate()

    def clear_dimensions(self) -> None:
        """Clears dimension rows cache before re-syncing from view."""
        self.dimensions.clear()

    def add_dimension_row(self, length: float, width: float, height: float, quantity: int) -> None:
        """Adds a dimension entry and recalculates volume and weights."""
        self.dimensions.append(
            {
                "length": float(length),
                "width": float(width),
                "height": float(height),
                "quantity": int(quantity),
            }
        )
        self._recalculate()

    def add_attachment(self, filename: str, file_path: str) -> None:
        """Tracks inquiry attachment files."""
        self.attachments.append({"filename": filename, "file_path": file_path})

    def _normalize_transport_type(self) -> str:
        """
        Normalizes UI transport_mode (Persian/English) into a stable internal type.
        Returns one of: 'air', 'sea', 'road'
        """
        m = (self.transport_mode or "").strip().lower()
        if "هوایی" in m or "air" in m:
            return "air"
        if "دریایی" in m or "sea" in m or "ocean" in m:
            return "sea"
        return "road"

    def _recalculate(self) -> None:
        """
        Recalculates total CBM, volumetric weight, and chargeable weight.
        Emits calculations_updated signal to update UI.
        """
        total_cbm = 0.0
        for dim in self.dimensions:
            volume = (dim["length"] * dim["width"] * dim["height"]) / 1_000_000.0
            total_cbm += volume * dim["quantity"]

        transport_type = self._normalize_transport_type()
        if transport_type == "air":
            volumetric_factor = 166.67
        elif transport_type == "sea":
            volumetric_factor = 1000.0
        else:
            volumetric_factor = 333.33

        volumetric_weight = total_cbm * volumetric_factor
        chargeable_weight = max(self.gross_weight, volumetric_weight)

        calc_results = {
            "total_cbm": round(total_cbm, 4),
            "gross_weight": round(self.gross_weight, 2),
            "volumetric_weight": round(volumetric_weight, 2),
            "chargeable_weight": round(chargeable_weight, 2),
            "transport_type": transport_type,
            "transport_mode": self.transport_mode,
        }

        self.calculations_updated.emit(calc_results)

    @staticmethod
    def _extract_inquiry_number(created_case: Any) -> str:
        """
        Robust extraction for inquiry_number from service result.
        """
        if created_case is None:
            return ""

        if hasattr(created_case, "inquiry_number"):
            try:
                val = getattr(created_case, "inquiry_number")
                if val is not None:
                    return str(val)
            except Exception:
                pass

        if isinstance(created_case, dict):
            for k in ("inquiry_number", "inquiryNo", "number", "code", "id"):
                if k in created_case and created_case[k] is not None:
                    return str(created_case[k])

        return str(created_case)

    def submit_form(self, metadata: Dict[str, Any]) -> None:
        """
        Validates form data and delegates creation to InquiryService.
        """
        try:
            logger.info("Submitting inquiry case...")

            transport_type = self._normalize_transport_type()

            payload: Dict[str, Any] = {
                **(metadata or {}),
                "dimensions": self.dimensions,
                "attachments": self.attachments,
                "gross_weight": self.gross_weight,
                "transport_mode": self.transport_mode,
                "transport_type": transport_type,
                "mode": transport_type,
            }

            if self.inquiry_service and hasattr(self.inquiry_service, "create_inquiry"):
                created_case = self.inquiry_service.create_inquiry(payload)
                inquiry_number = self._extract_inquiry_number(created_case)
                if not inquiry_number:
                    inquiry_number = "INQ-UNKNOWN"
            else:
                import uuid
                inquiry_number = f"INQ-DEV-{uuid.uuid4().hex[:6].upper()}"

            self.submission_success.emit(str(inquiry_number))

        except Exception as exc:
            logger.error("Submission failed: %s", exc, exc_info=True)
            self.submission_failed.emit(str(exc))
