"""DB audit helper for DDV_ERP.

Checks that the canonical SQLAlchemy ``Base``, the domain models and the
master-data registry can be imported and that the resulting metadata
contains the expected tables.

Run it explicitly with::

    python scripts/db_audit.py

Importing this module must have no side effects, therefore every check
lives inside :func:`main` which is guarded by ``if __name__ == "__main__":``.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def main() -> int:
    """Run the audit and return a process exit code (0 = success)."""
    print("=" * 65)
    print("--- بررسی مسیرهای واقعی دیتابیس DDV_ERP ---")
    print("=" * 65)

    # 1. تست Base
    try:
        from src.infrastructure.database.base import Base
    except Exception as exc:  # noqa: BLE001 - diagnostic script
        print(f"1. [FAIL] خطا در Base: {exc}")
        return 1
    print("1. [OK] کلاس Base از src.infrastructure.database.base لود شد.")

    # 2. تست مدل‌های Shipment از مسیر واقعی src.domains
    try:
        from src.domains.shipment import models as shipment_models

        print("2. [OK] مدل‌های Shipment (InquiryCase, ...) با موفقیت بارگذاری شدند.")
        print(f"   -> ماژول: {shipment_models.__name__}")
    except Exception as exc:  # noqa: BLE001 - diagnostic script
        print(f"2. [FAIL] خطا در بارگذاری Shipment: {exc}")

    # 3. تست رجیستری مستر دیتا
    try:
        from src.infrastructure.database.registry import register_models
    except Exception as exc:  # noqa: BLE001 - diagnostic script
        print(f"3. [FAIL] خطا در لود Registry: {exc}")
    else:
        print("3. [OK] ماژول Registry یافت شد. در حال اجرای register_models()...")
        try:
            register_models()
            print("   -> تمام مدل‌های مستر دیتا رجیستر شدند.")
        except Exception as reg_err:  # noqa: BLE001 - diagnostic script
            print(f"   -> [FAIL] خطا حین اجرای register_models: {reg_err}")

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

    return 0


if __name__ == "__main__":
    sys.exit(main())
