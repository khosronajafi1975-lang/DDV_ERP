import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.infrastructure.database.session import get_session_manager
from sqlalchemy import text

def inspect():
    with get_session_manager().session_scope() as session:
        tables = session.execute(text("""
            SELECT table_schema, table_name 
            FROM information_schema.tables 
            WHERE table_schema NOT IN ('information_schema', 'pg_catalog')
            ORDER BY table_schema, table_name;
        """)).fetchall()
        print("TABLES FOUND IN DATABASE:")
        for schema, tbl in tables:
            print(f" - {schema}.{tbl}")

if __name__ == "__main__":
    inspect()
