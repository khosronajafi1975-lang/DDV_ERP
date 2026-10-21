"""CLI runner for Master Data seeding.

این اسکریپت **idempotent** است و از ``session_scope`` استفاده می‌کند تا
تراکنش به‌درستی commit شود. نسخهٔ قبلی از ``Session`` خام استفاده می‌کرد و
بدون ``commit`` داده‌ها هنگام ``close()`` rollback می‌شدند (و اسکریپت با این
باگ، «درج موفق» گزارش می‌کرد در حالی که جدول خالی می‌ماند).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import text  # noqa: E402

from config.database import database_config  # noqa: E402
from src.infrastructure.database.bootstrap import bootstrap_database  # noqa: E402
from src.infrastructure.database.seeder import seed_masterdata  # noqa: E402

#: توالی‌های شماره‌گذاری اسناد. بدون این‌ها، سرویس شماره‌گذاری
#: (``DocumentNumberGenerator``) نمی‌تواند شمارهٔ پرونده/استعلام تولید کند.
DOCUMENT_SEQUENCES = (
    ("INQUIRY", "INQ", "-", 6),
    ("SHIPMENT_FILE", "SF", "-", 6),
    ("CUSTOMER", "CUST", "-", 6),
    ("DOCUMENT_TEMPLATE", "TPL", "-", 4),
)


def _seed_document_sequences(session) -> dict[str, int]:
    """درج توالی‌های شماره‌گذاری (idempotent)."""
    inserted = 0
    for document_type, prefix, suffix, padding in DOCUMENT_SEQUENCES:
        exists = session.execute(
            text("SELECT id FROM masterdata.md_document_sequences WHERE document_type = :document_type"),
            {"document_type": document_type},
        ).fetchone()
        if exists:
            continue
        session.execute(
            text(
                "INSERT INTO masterdata.md_document_sequences "
                "(document_type, prefix, suffix, padding, current_value, is_active) "
                "VALUES (:document_type, :prefix, :suffix, :padding, 0, true)"
            ),
            {
                "document_type": document_type,
                "prefix": prefix,
                "suffix": suffix,
                "padding": padding,
            },
        )
        inserted += 1
    return {"document_sequences": inserted}


def run() -> int:
    """اجرای seed داده‌های مرجع."""
    # رمز عبور هرگز نباید در خروجی کنسول چاپ شود.
    masked_url = database_config.url.replace(f":{database_config.password}@", ":***@")
    print(
        f"Connecting to database: {database_config.name} at "
        f"{database_config.host}:{database_config.port} via {masked_url}"
    )

    db_manager = bootstrap_database()
    session = db_manager.get_session()
    try:
        print("Seeding master data...")
        counts = seed_masterdata(session)
        counts.update(_seed_document_sequences(session))
        session.commit()
        print("Master data seeded successfully:")
        for name, value in counts.items():
            print(f" - {name}: {value} records inserted.")
    except Exception as exc:
        session.rollback()
        print(f"Error during seeding: {exc}")
        raise
    finally:
        session.close()
    return 0


if __name__ == "__main__":
    sys.exit(run())
