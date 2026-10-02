import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

print("=" * 65)
print("--- بررسی مسیرهای واقعی دیتابیس DDV_ERP ---")
print("=" * 65)

# 1. تست Base
try:
    from src.infrastructure.database.base import Base
    print("1. [OK] کلاس Base از src.infrastructure.database.base لود شد.")
except Exception as e:
    print(f"1. [FAIL] خطا در Base: {e}")
    sys.exit(1)

# 2. تست مدل‌های Shipment از مسیر واقعی src.domains
try:
    from src.domains.shipment import models as shipment_models
    print("2. [OK] مدل‌های Shipment (InquiryCase, ...) با موفقیت بارگذاری شدند.")
except Exception as e:
    print(f"2. [FAIL] خطا در بارگذاری Shipment: {e}")

# 3. تست رجیستری مستر دیتا
try:
    from src.infrastructure.database.registry import register_models
    print("3. [OK] ماژول Registry یافت شد. در حال اجرای register_models()...")
    try:
        register_models()
        print("   -> تمام مدل‌های مستر دیتا رجیستر شدند.")
    except Exception as reg_err:
        print(f"   -> [FAIL] خطا حین اجرای register_models: {reg_err}")
except Exception as e:
    print(f"3. [FAIL] خطا در لود Registry: {e}")

# 4. نمایش جداول ثبت شده نهایی
print("\n" + "-" * 45)
print("لیست جداول شناخته شده در Base.metadata:")
tables = list(Base.metadata.tables.keys())
if tables:
    for tbl in tables:
        print(f"  ✓ {tbl}")
else:
    print("  (هنوز هیچ مدلی رجیستر نشده است)")
print("-" * 45)
