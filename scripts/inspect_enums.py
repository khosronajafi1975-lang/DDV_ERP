import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text

from src.infrastructure.database.session import get_session_manager


def inspect_enums():
    with get_session_manager().session_scope() as session:
        enums = session.execute(
            text("""
            SELECT t.typname, e.enumlabel
            FROM pg_type t
            JOIN pg_enum e ON t.oid = e.enumtypid
            JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace
            ORDER BY t.typname, e.enumsortorder;
        """)
        ).fetchall()
        print("DATABASE ENUMS AND VALUES:")
        current_type = None
        for typ, label in enums:
            if typ != current_type:
                print(f"\n[{typ}]")
                current_type = typ
            print(f"  - {label}")


if __name__ == "__main__":
    inspect_enums()
