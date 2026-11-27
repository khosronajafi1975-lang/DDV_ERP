import sys
import os
try:
    from config.database import engine
    from sqlalchemy import text
    with engine.connect() as conn:
        res = conn.execute(text('SELECT current_database(), current_user, version();')).fetchone()
        print(f'DB_OK: db={res[0]}, user={res[1]}')
except Exception as e:
    print(f'DB_ERROR: {e}', file=sys.stderr)
    sys.exit(1)
