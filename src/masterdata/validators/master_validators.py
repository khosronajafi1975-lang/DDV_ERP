import re
from pydantic import AfterValidator
from typing_extensions import Annotated

def validate_iso_currency(v: str) -> str:
    if not re.match(r"^[A-Z]{3}$", v):
        raise ValueError("Invalid ISO Currency Code (must be 3 uppercase letters)")
    return v

def validate_tax_id(v: str) -> str:
    if len(v) < 5:
        raise ValueError("Tax ID too short")
    return v

ISOCurrency = Annotated[str, AfterValidator(validate_iso_currency)]
TaxID = Annotated[str, AfterValidator(validate_tax_id)]
