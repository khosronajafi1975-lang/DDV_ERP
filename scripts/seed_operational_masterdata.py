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
            ("KG", "کیلوگرم", "وزن"),
            ("TON", "تن", "وزن"),
            ("CBM", "متر مکعب", "حجم"),
            ("PKG", "بسته / کارتن", "بسته‌بندی"),
            ("PAL", "پالت", "بسته‌بندی"),
            ("TEU", "کانتینر ۲۰ فوت", "تجهیزات"),
            ("FEU", "کانتینر ۴۰ فوت", "تجهیزات"),
        ]

        # Check existing columns for md_units
        unit_cols = [
            r[0] for r in session.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_schema = 'masterdata' AND table_name = 'md_units';
            """)).fetchall()
        ]

        if "code" in unit_cols and "name" in unit_cols:
            for code, name, category in units_data:
                extra_col = ", category" if "category" in unit_cols else ""
                extra_val = f", '{category}'" if "category" in unit_cols else ""
                session.execute(text(f"""
                    INSERT INTO masterdata.md_units (code, name{extra_col})
                    VALUES (:code, :name{extra_val})
                    ON CONFLICT DO NOTHING;
                """), {"code": code, "name": name})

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
