import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text

from src.infrastructure.database.session import get_session_manager


def inspect():
    with get_session_manager().session_scope() as session:
        cols = session.execute(
            text("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = 'inquiry_cases'
            ORDER BY ordinal_position;
        """)
        ).fetchall()
        print("COLUMNS IN public.inquiry_cases:")
        for col, dtype, nullable in cols:
            print(f" - {col} ({dtype}, nullable={nullable})")

        fks = session.execute(
            text("""
            SELECT
                tc.constraint_name,
                kcu.column_name,
                ccu.table_schema AS foreign_table_schema,
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
              ON tc.constraint_name = kcu.constraint_name
              AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
              ON ccu.constraint_name = tc.constraint_name
            WHERE tc.constraint_type = 'FOREIGN KEY'
              AND tc.table_name = 'inquiry_cases';
        """)
        ).fetchall()
        print("\nFOREIGN KEYS IN public.inquiry_cases:")
        for r in fks:
            print(f" - {r[1]} -> {r[2]}.{r[3]}({r[4]})")


if __name__ == "__main__":
    inspect()
