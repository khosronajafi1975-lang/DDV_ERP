import json
from config.database import engine
from sqlalchemy import inspect

inspector = inspect(engine)
schemas = inspector.get_schema_names()
tables = {}
for s in schemas:
    if s not in ('information_schema', 'pg_catalog', 'pg_toast'):
        tables[s] = inspector.get_table_names(schema=s)

print(json.dumps(tables, indent=2))
