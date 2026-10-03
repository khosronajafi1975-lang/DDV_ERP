import sys
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.infrastructure.database.session import get_session_manager
from sqlalchemy import text

def seed():
    session_manager = get_session_manager()
    with session_manager.session_scope() as session:
        print("[1/2] Seeding masterdata.md_units...")
        units_data = [
            {"code": "KG", "name_fa": "کیلوگرم", "name_en": "Kilogram", "unit_type": "WEIGHT", "base_conversion_rate": 1.0, "is_active": True},
            {"code": "TON", "name_fa": "تن", "name_en": "Metric Ton", "unit_type": "WEIGHT", "base_conversion_rate": 1000.0, "is_active": True},
            {"code": "CBM", "name_fa": "متر مکعب", "name_en": "Cubic Meter", "unit_type": "VOLUME", "base_conversion_rate": 1.0, "is_active": True},
            {"code": "PKG", "name_fa": "بسته / کارتن", "name_en": "Package", "unit_type": "PACKAGE", "base_conversion_rate": 1.0, "is_active": True},
            {"code": "PAL", "name_fa": "پالت", "name_en": "Pallet", "unit_type": "PACKAGE", "base_conversion_rate": 1.0, "is_active": True},
            {"code": "TEU", "name_fa": "کانتینر ۲۰ فوت", "name_en": "Twenty-foot Equivalent Unit", "unit_type": "CONTAINER", "base_conversion_rate": 1.0, "is_active": True},
            {"code": "FEU", "name_fa": "کانتینر ۴۰ فوت", "name_en": "Forty-foot Equivalent Unit", "unit_type": "CONTAINER", "base_conversion_rate": 2.0, "is_active": True},
        ]

        for unit in units_data:
            existing = session.execute(
                text("SELECT id FROM masterdata.md_units WHERE code = :code"),
                {"code": unit["code"]}
            ).fetchone()
            if not existing:
                session.execute(text("""
                    INSERT INTO masterdata.md_units (code, name_fa, name_en, unit_type, base_conversion_rate, is_active)
                    VALUES (:code, :name_fa, :name_en, :unit_type, :base_conversion_rate, :is_active)
                """), unit)
                print(f" -> Inserted unit: {unit['code']} ({unit['name_fa']})")
            else:
                print(f" -> Unit {unit['code']} already exists.")

        print("[2/2] Seeding public.inquiry_cases...")
        cases_data = [
            {
                "inquiry_number": "INQ-2026-001",
                "created_at": datetime.now(timezone.utc),
                "cargo_readiness_date": datetime.now(timezone.utc),
                "priority": "HIGH",
                "customer_name": "شرکت پتروشیمی پارس",
                "contact_person": "مهندس رضایی",
                "contact_phone": "+989121112233",
                "business_field": "پتروشیمی و پلیمر",
                "origin_country": "چین",
                "origin_city": "شانگهای",
                "destination_country": "ایران",
                "incoterms": "FOB",
                "transport_mode": "SEA",
                "is_customs_clearance": True,
                "is_pickup_service": False,
                "is_insurance_required": True,
                "is_hazardous": False,
                "is_stackable": True,
                "gross_weight": 14500.0,
                "net_weight": 14000.0,
                "chargeable_weight": 14500.0
            },
            {
                "inquiry_number": "INQ-2026-002",
                "created_at": datetime.now(timezone.utc),
                "cargo_readiness_date": datetime.now(timezone.utc),
                "priority": "URGENT",
                "customer_name": "تجهیزات پزشکی سینا",
                "contact_person": "دکتر کمالی",
                "contact_phone": "+989123334455",
                "business_field": "تجهیزات بیمارستانی",
                "origin_country": "آلمان",
                "origin_city": "فرانکفورت",
                "destination_country": "ایران",
                "incoterms": "EXW",
                "transport_mode": "AIR",
                "is_customs_clearance": True,
                "is_pickup_service": True,
                "is_insurance_required": True,
                "is_hazardous": False,
                "is_stackable": False,
                "gross_weight": 620.0,
                "net_weight": 580.0,
                "chargeable_weight": 850.0
            },
            {
                "inquiry_number": "INQ-2026-003",
                "created_at": datetime.now(timezone.utc),
                "cargo_readiness_date": datetime.now(timezone.utc),
                "priority": "MEDIUM",
                "customer_name": "صنایع فولاد کاسپین",
                "contact_person": "مهندس یوسفی",
                "contact_phone": "+989129998877",
                "business_field": "فلزات و ماشین‌آلات",
                "origin_country": "ترکیه",
                "origin_city": "استانبول",
                "destination_country": "ایران",
                "incoterms": "CIF",
                "transport_mode": "ROAD",
                "is_customs_clearance": False,
                "is_pickup_service": False,
                "is_insurance_required": True,
                "is_hazardous": False,
                "is_stackable": True,
                "gross_weight": 22000.0,
                "net_weight": 21500.0,
                "chargeable_weight": 22000.0
            }
        ]

        for case in cases_data:
            existing = session.execute(text("""
                SELECT id FROM public.inquiry_cases WHERE inquiry_number = :inquiry_number;
            """), {"inquiry_number": case["inquiry_number"]}).fetchone()

            if not existing:
                session.execute(text("""
                    INSERT INTO public.inquiry_cases (
                        inquiry_number, created_at, cargo_readiness_date, priority,
                        customer_name, contact_person, contact_phone, business_field,
                        origin_country, origin_city, destination_country,
                        incoterms, transport_mode, is_customs_clearance,
                        is_pickup_service, is_insurance_required, is_hazardous,
                        is_stackable, gross_weight, net_weight, chargeable_weight
                    ) VALUES (
                        :inquiry_number, :created_at, :cargo_readiness_date, :priority,
                        :customer_name, :contact_person, :contact_phone, :business_field,
                        :origin_country, :origin_city, :destination_country,
                        :incoterms, :transport_mode, :is_customs_clearance,
                        :is_pickup_service, :is_insurance_required, :is_hazardous,
                        :is_stackable, :gross_weight, :net_weight, :chargeable_weight
                    );
                """), case)
                print(f" -> Inserted inquiry: {case['inquiry_number']}")
            else:
                print(f" -> Inquiry {case['inquiry_number']} already exists.")

    print("\nOperational masterdata & seed inquiry cases populated successfully!")

if __name__ == "__main__":
    seed()
