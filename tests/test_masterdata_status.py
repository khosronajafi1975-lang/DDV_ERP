import pytest
from sqlalchemy import text
from src.infrastructure.database.session_manager import get_session_manager

def test_operational_masterdata_and_inquiry_counts():
    """بررسی اتصال به دیتابیس عملیاتی و شمارش رکوردهای Seeding شده"""
    session_mgr = get_session_manager()
    with session_mgr.session_scope() as session:
        # ۱. شمارش رکوردهای استعلام پرونده‌ها
        res_inquiries = session.execute(text("SELECT count(*) FROM inquiry_cases")).scalar()
        assert res_inquiries >= 3, f"تعداد پرونده‌های استعلام کمتر از مقدار مورد انتظار است: {res_inquiries}"

        # ۲. شمارش رکوردهای واحد‌های اندازه‌گیری (Units)
        try:
            res_units = session.execute(text("SELECT count(*) FROM masterdata.md_units")).scalar()
        except Exception:
            res_units = session.execute(text("SELECT count(*) FROM md_units")).scalar()
        assert res_units >= 5, f"تعداد واحدهای اندازه‌گیری کمتر از مقدار Seeding است: {res_units}"

        print(f"\n[OK] تعداد پرونده‌های استعلام: {res_inquiries}")
        print(f"[OK] تعداد رکوردهای واحدهای اندازه‌گیری: {res_units}")
