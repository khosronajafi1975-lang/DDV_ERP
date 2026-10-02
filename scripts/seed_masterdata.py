"""
CLI runner for Master Data seeding.
"""
import sys
from os.path import abspath, dirname, join

sys.path.insert(0, abspath(join(dirname(__file__), '..')))

from config.database import database_config
from src.infrastructure.database.bootstrap import bootstrap_database
from src.infrastructure.database.seeder import seed_masterdata

def run():
    print(f"Connecting to database: {database_config.name} at {database_config.host}:{database_config.port} via {database_config.url.split('@')[0]}...")
    db_manager = bootstrap_database()
    session = db_manager.get_session()
    try:
        print("Seeding master data...")
        counts = seed_masterdata(session)
        print("Master data seeded successfully:")
        for k, v in counts.items():
            print(f" - {k}: {v} records inserted.")
    except Exception as e:
        session.rollback()
        print(f"Error during seeding: {e}")
        raise e
    finally:
        session.close()

if __name__ == "__main__":
    run()
