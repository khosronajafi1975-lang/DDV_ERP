"""
Master Data Idempotent Seeder for DDV_ERP.
Populates core countries, currencies, measurement units, and base company.
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.core.enums import UnitType
from src.masterdata.base.units import MeasurementUnit
from src.masterdata.finance.currencies import Currency
from src.masterdata.geography.core_models import Country
from src.masterdata.organization.companies import Company


def seed_masterdata(session: Session) -> dict[str, int]:
    """Insert the reference master data that is missing in ``session``.

    The operation is idempotent: a row is only inserted when its natural key
    is not present yet.  The caller owns the transaction.
    """
    inserted_counts = {"countries": 0, "currencies": 0, "units": 0, "companies": 0}

    # 1. Countries
    countries_data: list[dict[str, Any]] = [
        {"iso_code_2": "IR", "iso_code_3": "IRN", "name_fa": "ایران", "name_en": "Iran", "phone_code": "+98"},
        {
            "iso_code_2": "AE",
            "iso_code_3": "ARE",
            "name_fa": "امارات متحده عربی",
            "name_en": "United Arab Emirates",
            "phone_code": "+971",
        },
        {"iso_code_2": "CN", "iso_code_3": "CHN", "name_fa": "چین", "name_en": "China", "phone_code": "+86"},
        {"iso_code_2": "TR", "iso_code_3": "TUR", "name_fa": "ترکیه", "name_en": "Turkey", "phone_code": "+90"},
        {"iso_code_2": "DE", "iso_code_3": "DEU", "name_fa": "آلمان", "name_en": "Germany", "phone_code": "+49"},
        {"iso_code_2": "OM", "iso_code_3": "OMN", "name_fa": "عمان", "name_en": "Oman", "phone_code": "+968"},
        {"iso_code_2": "QA", "iso_code_3": "QAT", "name_fa": "قطر", "name_en": "Qatar", "phone_code": "+974"},
        {"iso_code_2": "RU", "iso_code_3": "RUS", "name_fa": "روسیه", "name_en": "Russia", "phone_code": "+7"},
    ]
    existing_country_codes = set(session.scalars(select(Country.iso_code_2)).all())
    for item in countries_data:
        if item["iso_code_2"] not in existing_country_codes:
            session.add(Country(**item))
            inserted_counts["countries"] += 1

    # 2. Currencies
    currencies_data: list[dict[str, Any]] = [
        {"code": "IRR", "name": "Iranian Rial", "symbol": "﷼", "decimal_places": 0, "is_base": True, "is_active": True},
        {"code": "USD", "name": "US Dollar", "symbol": "$", "decimal_places": 2, "is_base": False, "is_active": True},
        {"code": "EUR", "name": "Euro", "symbol": "€", "decimal_places": 2, "is_base": False, "is_active": True},
        {
            "code": "AED",
            "name": "UAE Dirham",
            "symbol": "د.إ",
            "decimal_places": 2,
            "is_base": False,
            "is_active": True,
        },
        {
            "code": "CNY",
            "name": "Chinese Yuan",
            "symbol": "¥",
            "decimal_places": 2,
            "is_base": False,
            "is_active": True,
        },
    ]
    existing_curr_codes = set(session.scalars(select(Currency.code)).all())
    for item in currencies_data:
        if item["code"] not in existing_curr_codes:
            session.add(Currency(**item))
            inserted_counts["currencies"] += 1

    # 3. Measurement Units
    units_data: list[dict[str, Any]] = [
        {
            "code": "KG",
            "name_fa": "کیلوگرم",
            "name_en": "Kilogram",
            "unit_type": UnitType.WEIGHT,
            "base_conversion_rate": 1.0,
            "is_active": True,
        },
        {
            "code": "TON",
            "name_fa": "تن",
            "name_en": "Metric Ton",
            "unit_type": UnitType.WEIGHT,
            "base_conversion_rate": 1000.0,
            "is_active": True,
        },
        {
            "code": "CTN",
            "name_fa": "کارتن",
            "name_en": "Carton",
            "unit_type": UnitType.PACKAGE,
            "base_conversion_rate": 1.0,
            "is_active": True,
        },
        {
            "code": "PLT",
            "name_fa": "پالت",
            "name_en": "Pallet",
            "unit_type": UnitType.PACKAGE,
            "base_conversion_rate": 1.0,
            "is_active": True,
        },
        {
            "code": "CBM",
            "name_fa": "متر مکعب",
            "name_en": "Cubic Meter",
            "unit_type": UnitType.VOLUME,
            "base_conversion_rate": 1.0,
            "is_active": True,
        },
        {
            "code": "TEU",
            "name_fa": "کانتینر ۲۰ فوت",
            "name_en": "20ft Container",
            "unit_type": UnitType.CONTAINER,
            "base_conversion_rate": 1.0,
            "is_active": True,
        },
        {
            "code": "FEU",
            "name_fa": "کانتینر ۴۰ فوت",
            "name_en": "40ft Container",
            "unit_type": UnitType.CONTAINER,
            "base_conversion_rate": 2.0,
            "is_active": True,
        },
        {
            "code": "PCS",
            "name_fa": "عدد / قطعه",
            "name_en": "Pieces",
            "unit_type": UnitType.QUANTITY,
            "base_conversion_rate": 1.0,
            "is_active": True,
        },
    ]
    existing_unit_codes = set(session.scalars(select(MeasurementUnit.code)).all())
    for item in units_data:
        if item["code"] not in existing_unit_codes:
            session.add(MeasurementUnit(**item))
            inserted_counts["units"] += 1

    # 4. Companies (Holding / Main Parent)
    companies_data: list[dict[str, Any]] = [
        {
            "code": "DDV-HQ",
            "name_en": "D.D. Vala Logistics & Trade Group",
            "name_local": "گروه تجارت و لجستیک بین‌الملل دی دی والا",
            "tax_id": "14000000001",
            "registration_no": "100001",
            "is_group_parent": True,
            "parent_id": None,
            "is_active": True,
        }
    ]
    existing_comp_codes = set(session.scalars(select(Company.code)).all())
    for item in companies_data:
        if item["code"] not in existing_comp_codes:
            session.add(Company(**item))
            inserted_counts["companies"] += 1

    session.commit()
    return inserted_counts
