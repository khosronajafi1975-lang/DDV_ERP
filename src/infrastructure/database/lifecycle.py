from __future__ import annotations

import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session

from config.database import database_config, DatabaseConfig
from src.infrastructure.database.base import Base

logger = logging.getLogger("DDV_ERP.Infrastructure")

class DatabaseManager:
    """Manages the lifecycle of synchronous database connections and sessions."""
    
    def __init__(self) -> None:
        db_url = database_config.url
        logger.info("Initializing database connection manager...")
        
        self.engine = create_engine(
            db_url,
            pool_size=database_config.pool_size,
            max_overflow=database_config.max_overflow,
            echo=database_config.echo
        )
        self.session_factory = sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False
        )
        self.Session = scoped_session(self.session_factory)

    def init_database(self) -> None:
        """Creates schemas and tables required for the application."""
        try:
            with self.engine.begin() as connection:
                logger.info("Creating schema 'masterdata' if it does not exist...")
                connection.execute(text("CREATE SCHEMA IF NOT EXISTS masterdata;"))
                
            logger.info("Generating database tables from registered metadata...")
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database schemas and tables initialized successfully.")
            
        except Exception as e:
            logger.critical(f"Failed to initialize database structures: {str(e)}")
            raise e

    def get_session(self):
        """Returns a new database session context manager."""
        return self.Session()
