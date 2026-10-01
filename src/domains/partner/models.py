# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime
from datetime import datetime
from src.core.database import Base

class Partner(Base):
    __tablename__ = "partners"

    id = Column(Integer, primary_key=True, autoincrement=True)
    partner_code = Column(String(50), unique=True, nullable=False, index=True)
    company_name = Column(String(200), nullable=False)
    partner_type = Column(String(50), nullable=False) # فورواردر, کریر, ترخیص‌کار, کارگزار, انباردار, تأمین‌کننده
    national_id = Column(String(30), nullable=True)   # شناسه ملی / شماره ثبت
    economic_code = Column(String(30), nullable=True) # کد اقتصادی / مالیاتی
    contact_person = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(100), nullable=True)
    country_city = Column(String(100), default="ایران / تهران")
    credit_limit = Column(Numeric(18, 2), default=0.0)
    currency = Column(String(10), default="IRR")      # IRR, USD, EUR, AED, CNY
    status = Column(String(30), default="فعال")       # فعال, در حال اعتبارسنجی, مسدود
    bank_swift = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)