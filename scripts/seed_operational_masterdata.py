"""Seed داده‌های عملیاتی (استعلام‌های حمل و پرونده‌های DG01).

این اسکریپت **idempotent** است: هر رکورد با کلید طبیعی‌اش بررسی و در صورت
وجود، نادیده گرفته می‌شود.

نکتهٔ مهم: ستون‌های درج‌شده باید دقیقاً با اسکیمای جاری (تولیدشده توسط
Alembic) منطبق باشند. نسخهٔ قبلی این اسکریپت ستون‌هایی مانند
``cargo_readiness_date``، ``priority``، ``incoterms`` و ``gross_weight`` را
درج می‌کرد که **در اسکیما وجود ندارند** و در نتیجه هر اجرا با
``UndefinedColumn`` شکست می‌خورد.
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text  # noqa: E402

from src.infrastructure.database.session import get_session_manager  # noqa: E402

UNITS: list[dict] = [
    {
        "code": "KG",
        "name_fa": "کیلوگرم",
        "name_en": "Kilogram",
        "unit_type": "WEIGHT",
        "base_conversion_rate": 1.0,
        "is_active": True,
    },
    {
        "code": "TON",
        "name_fa": "تن",
        "name_en": "Metric Ton",
        "unit_type": "WEIGHT",
        "base_conversion_rate": 1000.0,
        "is_active": True,
    },
    {
        "code": "CBM",
        "name_fa": "متر مکعب",
        "name_en": "Cubic Meter",
        "unit_type": "VOLUME",
        "base_conversion_rate": 1.0,
        "is_active": True,
    },
    {
        "code": "CTN",
        "name_fa": "کارتن",
        "name_en": "Carton",
        "unit_type": "PACKAGE",
        "base_conversion_rate": 1.0,
        "is_active": True,
    },
    {
        "code": "PLT",
        "name_fa": "پالت",
        "name_en": "Pallet",
        "unit_type": "PACKAGE",
        "base_conversion_rate": 1.0,
        "is_active": True,
    },
    {
        "code": "TEU",
        "name_fa": "کانتینر ۲۰ فوت",
        "name_en": "Twenty-foot Equivalent Unit",
        "unit_type": "CONTAINER",
        "base_conversion_rate": 1.0,
        "is_active": True,
    },
    {
        "code": "FEU",
        "name_fa": "کانتینر ۴۰ فوت",
        "name_en": "Forty-foot Equivalent Unit",
        "unit_type": "CONTAINER",
        "base_conversion_rate": 2.0,
        "is_active": True,
    },
    {
        "code": "PCS",
        "name_fa": "عدد / قطعه",
        "name_en": "Pieces",
        "unit_type": "QUANTITY",
        "base_conversion_rate": 1.0,
        "is_active": True,
    },
]

#: استعلام‌های نمونه. ستون‌ها باید با ``public.inquiry_cases`` منطبق باشند.
INQUIRIES: list[dict] = [
    {
        "inquiry_number": "INQ-2026-001",
        "customer_name": "شرکت پتروشیمی پارس",
        "status": "CONFIRMED",
        "transport_mode": "SEA",
        "cargo_type": "PETROCHEMICAL",
        "origin_country": "چین",
        "origin_city": "شانگهای",
        "destination_country": "ایران",
        "destination_city": "بندرعباس",
        "incoterm": "FOB",
        "total_weight_kg": 14500.0,
        "total_volume_cbm": 28.0,
        "volumetric_weight": 4666.667,
        "chargeable_weight": 14500.0,
        "quote_total": 412_000_000.0,
        "target_price": 40_000_000.0,
        "currency": "IRR",
        "notes": "محموله فله پتروشیمی — نیازمند گواهی مبدأ",
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
    },
    {
        "inquiry_number": "INQ-2026-002",
        "customer_name": "تجهیزات پزشکی سینا",
        "status": "QUOTED",
        "transport_mode": "AIR",
        "cargo_type": "MEDICAL_DEVICE",
        "origin_country": "آلمان",
        "origin_city": "فرانکفورت",
        "destination_country": "ایران",
        "destination_city": "تهران",
        "incoterm": "EXW",
        "total_weight_kg": 620.0,
        "total_volume_cbm": 2.4,
        "volumetric_weight": 850.0,
        "chargeable_weight": 850.0,
        "quote_total": 685_000_000.0,
        "target_price": 62_000_000.0,
        "currency": "IRR",
        "notes": "تجهیزات بیمارستانی — مجوز وزارت بهداشت لازم است",
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
    },
    {
        "inquiry_number": "INQ-2026-003",
        "customer_name": "صنایع فولاد کاسپین",
        "status": "DRAFT",
        "transport_mode": "ROAD",
        "cargo_type": "STEEL_COIL",
        "origin_country": "ترکیه",
        "origin_city": "استانبول",
        "destination_country": "ایران",
        "destination_city": "بندر Abbas",
        "incoterm": "CIF",
        "total_weight_kg": 22000.0,
        "total_volume_cbm": 66.0,
        "volumetric_weight": 22000.0,
        "chargeable_weight": 22000.0,
        "quote_total": 940_000_000.0,
        "target_price": 85_000_000.0,
        "currency": "IRR",
        "notes": "کویل فولادی — ترخیص گمرکی در بندرعباس",
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
    },
]

#: ابعاد کالا به ازای هر استعلام: (شمارهٔ استعلام، طول، عرض، ارتفاع، تعداد).
DIMENSIONS: list[tuple[str, float, float, float, int]] = [
    ("INQ-2026-001", 120.0, 100.0, 140.0, 10),
    ("INQ-2026-002", 60.0, 50.0, 40.0, 20),
    ("INQ-2026-003", 200.0, 120.0, 110.0, 25),
]

#: خطوط پیش‌فاکتور: (شمارهٔ استعلام، نوع خدمت، ارز خرید، ارز فروش، توضیح).
QUOTE_LINES: list[tuple[str, str, float, float, str]] = [
    ("INQ-2026-001", "OCEAN_FREIGHT", 330_000_000.0, 412_000_000.0, "حمل دریایی FCL"),
    ("INQ-2026-001", "CUSTOMS_CLEARANCE", 30_000_000.0, 38_000_000.0, "ترخیص گمرکی"),
    ("INQ-2026-002", "AIR_FREIGHT", 560_000_000.0, 685_000_000.0, "حمل هوایی"),
    ("INQ-2026-002", "INSURANCE", 25_000_000.0, 32_000_000.0, "بیمهٔ بار"),
    ("INQ-2026-003", "ROAD_FREIGHT", 760_000_000.0, 940_000_000.0, "حمل جاده‌ای TIR"),
]


#: مشتریان نمونهٔ CRM (idempotent). ستون‌ها با ``public.crm_customers`` منطبق‌اند.
CUSTOMERS: list[dict] = [
    {
        "customer_code": "CUST-000001",
        "name": "شرکت پتروشیمی پارس",
        "company_name": "شرکت پتروشیمی پارس (سهامی خاص)",
        "customer_type": "CORPORATE",
        "tier": "PLATINUM",
        "status": "ACTIVE",
        "national_id": "10103847291",
        "economic_code": "123456789012",
        "registration_number": "447285",
        "phone": "+982188554433",
        "mobile": "+989121112233",
        "email": "info@petropars.example",
        "city": "تهران",
        "province": "تهران",
        "postal_code": "1584743311",
        "address": "تهران، خیابان آفریقا، پلاک ۱۲",
        "credit_limit": 5_000_000_000.0,
        "current_balance": 1_250_000_000.0,
        "notes": "مشتری کلیدی — قرارداد حمل دریایی سالانه",
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
        "is_active": True,
        "is_deleted": False,
    },
    {
        "customer_code": "CUST-000002",
        "name": "تجهیزات پزشکی سینا",
        "company_name": "تجهیزات پزشکی سینا (با مسئولیت محدود)",
        "customer_type": "CORPORATE",
        "tier": "GOLD",
        "status": "ACTIVE",
        "national_id": "10320458736",
        "economic_code": "987654321098",
        "registration_number": "552190",
        "phone": "+982188661122",
        "mobile": "+989123334455",
        "email": "sales@sina-med.example",
        "city": "تهران",
        "province": "تهران",
        "postal_code": "1658953411",
        "address": "تهران، خیابان ولیعصر، برج نگین",
        "credit_limit": 2_000_000_000.0,
        "current_balance": 480_000_000.0,
        "notes": "نیازمند مجوز وزارت بهداشت برای محمولهٔ دارویی",
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
        "is_active": True,
        "is_deleted": False,
    },
    {
        "customer_code": "CUST-000003",
        "name": "صنایع فولاد کاسپین",
        "company_name": "صنایع فولاد کاسپین (سهامی عام)",
        "customer_type": "CORPORATE",
        "tier": "SILVER",
        "status": "ACTIVE",
        "national_id": "10131234567",
        "economic_code": "456789123045",
        "registration_number": "331022",
        "phone": "+982161234567",
        "mobile": "+989129998877",
        "email": "export@ caspian-steel.example".replace(" ", ""),
        "city": "بندرعباس",
        "province": "هرمزگان",
        "postal_code": "9876512345",
        "address": "بندرعباس، شهرک صنعتی شماره ۲",
        "credit_limit": 800_000_000.0,
        "current_balance": 120_000_000.0,
        "notes": "حمل جاده‌ای و ریلی کویل فولادی",
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
        "is_active": True,
        "is_deleted": False,
    },
]


def _seed_units(session) -> int:
    """درج واحدهای اندازه‌گیری (idempotent)."""
    inserted = 0
    for unit in UNITS:
        exists = session.execute(
            text("SELECT id FROM masterdata.md_units WHERE code = :code"),
            {"code": unit["code"]},
        ).fetchone()
        if exists:
            continue
        session.execute(
            text(
                "INSERT INTO masterdata.md_units "
                "(code, name_fa, name_en, unit_type, base_conversion_rate, is_active) "
                "VALUES (:code, :name_fa, :name_en, :unit_type, :base_conversion_rate, :is_active)"
            ),
            unit,
        )
        inserted += 1
        print(f" -> واحد {unit['code']} ({unit['name_fa']}) درج شد.")
    return inserted


def _seed_customers(session) -> int:
    """درج مشتریان نمونهٔ CRM (idempotent)."""
    inserted = 0
    for customer in CUSTOMERS:
        exists = session.execute(
            text("SELECT id FROM public.crm_customers WHERE customer_code = :c"),
            {"c": customer["customer_code"]},
        ).fetchone()
        if exists:
            continue
        session.execute(
            text(
                """
                INSERT INTO public.crm_customers (
                    customer_code, name, company_name, customer_type, tier, status,
                    national_id, economic_code, registration_number, phone, mobile,
                    email, city, province, postal_code, address, credit_limit,
                    current_balance, notes, created_at, updated_at, is_active, is_deleted
                ) VALUES (
                    :customer_code, :name, :company_name, :customer_type, :tier, :status,
                    :national_id, :economic_code, :registration_number, :phone, :mobile,
                    :email, :city, :province, :postal_code, :address, :credit_limit,
                    :current_balance, :notes, :created_at, :updated_at, :is_active, :is_deleted
                )
                """
            ),
            customer,
        )
        inserted += 1
        print(f" -> مشتری {customer['customer_code']} ({customer['name']}) درج شد.")
    return inserted


def _seed_inquiries(session) -> int:
    """درج استعلام‌های نمونه (idempotent)."""
    inserted = 0
    for case in INQUIRIES:
        exists = session.execute(
            text("SELECT id FROM public.inquiry_cases WHERE inquiry_number = :n"),
            {"n": case["inquiry_number"]},
        ).fetchone()
        if exists:
            print(f" -> استعلام {case['inquiry_number']} از قبل موجود است.")
            continue
        session.execute(
            text(
                """
                INSERT INTO public.inquiry_cases (
                    inquiry_number, customer_name, status, transport_mode, cargo_type,
                    origin_country, origin_city, destination_country, destination_city,
                    incoterm, total_weight_kg, total_volume_cbm, volumetric_weight,
                    chargeable_weight, quote_total, target_price, currency, notes,
                    created_at, updated_at
                ) VALUES (
                    :inquiry_number, :customer_name, :status, :transport_mode, :cargo_type,
                    :origin_country, :origin_city, :destination_country, :destination_city,
                    :incoterm, :total_weight_kg, :total_volume_cbm, :volumetric_weight,
                    :chargeable_weight, :quote_total, :target_price, :currency, :notes,
                    :created_at, :updated_at
                )
                """
            ),
            case,
        )
        inserted += 1
        print(f" -> استعلام {case['inquiry_number']} درج شد.")
    return inserted


def _seed_dimensions(session) -> int:
    """درج ابعاد کالا برای استعلام‌ها (idempotent)."""
    inserted = 0
    for inquiry_number, length, width, height, quantity in DIMENSIONS:
        case_id = session.execute(
            text("SELECT id FROM public.inquiry_cases WHERE inquiry_number = :n"),
            {"n": inquiry_number},
        ).fetchone()
        if not case_id:
            continue
        exists = session.execute(
            text(
                "SELECT id FROM public.inquiry_cargo_dimensions "
                "WHERE inquiry_case_id = :cid AND length_cm = :l "
                "AND width_cm = :w AND height_cm = :h"
            ),
            {"cid": case_id[0], "l": length, "w": width, "h": height},
        ).fetchone()
        if exists:
            continue
        session.execute(
            text(
                """
                INSERT INTO public.inquiry_cargo_dimensions
                    (inquiry_case_id, package_type, quantity, length_cm, width_cm,
                     height_cm, gross_weight_kg, is_stackable)
                VALUES (:cid, 'CTN', :qty, :l, :w, :h, :gw, true)
                """
            ),
            {
                "cid": case_id[0],
                "qty": quantity,
                "l": length,
                "w": width,
                "h": height,
                "gw": length * width * height * quantity / 1_000_000.0,
            },
        )
        inserted += 1
    return inserted


def _seed_quote_lines(session) -> int:
    """درج خطوط پیش‌فاکتور (idempotent)."""
    inserted = 0
    for inquiry_number, service_type, buy_rate, sell_rate, remarks in QUOTE_LINES:
        case_id = session.execute(
            text("SELECT id FROM public.inquiry_cases WHERE inquiry_number = :n"),
            {"n": inquiry_number},
        ).fetchone()
        if not case_id:
            continue
        exists = session.execute(
            text("SELECT id FROM public.inquiry_quote_lines WHERE inquiry_case_id = :cid AND service_type = :st"),
            {"cid": case_id[0], "st": service_type},
        ).fetchone()
        if exists:
            continue
        session.execute(
            text(
                """
                INSERT INTO public.inquiry_quote_lines
                    (inquiry_case_id, service_type, currency, buy_rate, sell_rate, remarks)
                VALUES (:cid, :st, 'IRR', :buy, :sell, :remarks)
                """
            ),
            {
                "cid": case_id[0],
                "st": service_type,
                "buy": buy_rate,
                "sell": sell_rate,
                "remarks": remarks,
            },
        )
        inserted += 1
    return inserted


def seed() -> int:
    """اجرای کامل seed داده‌های عملیاتی."""
    session_manager = get_session_manager()
    with session_manager.session_scope() as session:
        print("[1/5] واحدهای اندازه‌گیری ...")
        units = _seed_units(session)
        print("[2/5] مشتریان CRM ...")
        customers = _seed_customers(session)
        print("[3/5] استعلام‌های حمل ...")
        inquiries = _seed_inquiries(session)
        print("[4/5] ابعاد کالا ...")
        dimensions = _seed_dimensions(session)
        print("[5/5] خطوط پیش‌فاکتور ...")
        quotes = _seed_quote_lines(session)

    print(
        f"\n{datetime.now(UTC).isoformat(timespec='seconds')} | "
        f"واحدها: +{units} | مشتریان: +{customers} | استعلام‌ها: +{inquiries} | "
        f"ابعاد: +{dimensions} | خطوط پیش‌فاکتور: +{quotes}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(seed())
