"""Master-data validation helpers.

These validators are intentionally kept outside the entity definitions so that
structural master-data classes stay free of behavioural code.
"""

from __future__ import annotations

import re
from typing import Annotated

from pydantic import AfterValidator


def validate_iso_currency(v: str) -> str:
    """Validate an ISO 4217 alphabetic currency code."""
    if not re.match(r"^[A-Z]{3}$", v):
        raise ValueError("Invalid ISO Currency Code (must be 3 uppercase letters)")
    return v


def validate_tax_id(v: str) -> str:
    """Validate that a tax identifier is not trivially short."""
    if len(v) < 5:
        raise ValueError("Tax ID too short")
    return v


ISOCurrency = Annotated[str, AfterValidator(validate_iso_currency)]
TaxID = Annotated[str, AfterValidator(validate_tax_id)]

__all__ = [
    "ISOCurrency",
    "TaxID",
    "validate_iso_currency",
    "validate_tax_id",
]
