# -*- coding: utf-8 -*-
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float
from src.infrastructure.database.base import Base

class Customer(Base):
    __tablename__ = "crm_customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_code = Column(String(50), unique=True, nullable=False, index=True)
    company_name = Column(String(200), nullable=False)
    contact_person = Column(String(100), nullable=False)
    phone = Column(String(50), nullable=False)
    email = Column(String(100), nullable=True)
    customer_type = Column(String(50), default="حقوقی") # حقوقی / حقیقی / بین‌الملل
    credit_limit = Column(Float, default=0.0)
    status = Column(String(50), default="فعال") # فعال / تعلیق / بالقوه
    city_country = Column(String(100), default="تهران / ایران")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)