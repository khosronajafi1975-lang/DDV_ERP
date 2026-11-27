from sqlalchemy import text
from src.infrastructure.database.engine import get_engine

statements = (
    'ALTER TABLE masterdata.md_equipment_categories ALTER COLUMN created_at SET DEFAULT now()',
    'ALTER TABLE masterdata.md_equipment_types ALTER COLUMN created_at SET DEFAULT now()',
)
with get_engine().begin() as conn:
    for sql in statements:
        conn.execute(text(sql))
print('DEFAULTS_SET')
