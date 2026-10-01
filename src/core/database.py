# -*- coding: utf-8 -*-
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session, declarative_base

# تعریف پایه برای مدل‌ها
Base = declarative_base()

# تنظیمات دیتابیس (SQLite برای توسعه)
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ddvala.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

class DatabaseManager:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
        self.session_factory = sessionmaker(bind=self.engine)
        self.Session = scoped_session(self.session_factory)

    def get_session(self):
        return self.Session()

# شیء مرکزی برای استفاده در کل برنامه
db_manager = DatabaseManager()