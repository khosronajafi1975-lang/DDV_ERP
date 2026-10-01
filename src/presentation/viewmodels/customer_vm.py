# -*- coding: utf-8 -*-
from PySide6.QtCore import QObject, Signal
from src.domains.customer.repository import CustomerRepository

class CustomerViewModel(QObject):
    data_loaded = Signal(list)
    customer_added = Signal(bool, str)

    def __init__(self, repository: CustomerRepository):
        super().__init__()
        self.repo = repository
        self._seed_mock_if_empty()

    def _seed_mock_if_empty(self):
        try:
            if self.repo.count() == 0:
                mock_data = [
                    {"customer_code": "CUS-1403-01", "company_name": "شرکت بین‌المللی پارس ترانزیت", "contact_person": "مهندس رضوانی", "phone": "021-88776655", "email": "info@parstransit.com", "customer_type": "حقوقی", "credit_limit": 500000000.0, "status": "فعال", "city_country": "تهران / ایران"},
                    {"customer_code": "CUS-1403-02", "company_name": "بازرگانی تجارت آریا", "contact_person": "حاج احمد حسینی", "phone": "031-33221100", "email": "hosseini@ariatrade.ir", "customer_type": "حقوقی", "credit_limit": 350000000.0, "status": "فعال", "city_country": "اصفهان / ایران"},
                    {"customer_code": "CUS-1403-03", "company_name": "Global Cargo Dubai LLC", "contact_person": "Tariq Al-Mansoor", "phone": "+971-4-239918", "email": "tariq@globalcargo.ae", "customer_type": "بین‌الملل", "credit_limit": 1200000000.0, "status": "فعال", "city_country": "دبی / امارات"},
                    {"customer_code": "CUS-1403-04", "company_name": "صنایع پتروشیمی زاگرس", "contact_person": "دکتر کمالی", "phone": "021-22446688", "email": "procurement@zagros.co", "customer_type": "حقوقی", "credit_limit": 2500000000.0, "status": "فعال", "city_country": "عسلویه / ایران"},
                    {"customer_code": "CUS-1403-05", "company_name": "تجهیزات پزشکی سهند فارما", "contact_person": "خانم دکتر شمس", "phone": "041-35544332", "email": "shams@sahandpharma.com", "customer_type": "حقوقی", "credit_limit": 180000000.0, "status": "بالقوه", "city_country": "تبریز / ایران"},
                ]
                for item in mock_data:
                    self.repo.create(**item)
        except Exception:
            pass

    def load_customers(self):
        try:
            customers = self.repo.list_all()
            self.data_loaded.emit(customers)
        except Exception as e:
            self.data_loaded.emit([])

    def add_customer(self, code, name, contact, phone, email, ctype, limit, status, location):
        try:
            self.repo.create(
                customer_code=code,
                company_name=name,
                contact_person=contact,
                phone=phone,
                email=email,
                customer_type=ctype,
                credit_limit=float(limit) if limit else 0.0,
                status=status,
                city_country=location
            )
            self.customer_added.emit(True, "مشتری جدید با موفقیت ثبت شد.")
            self.load_customers()
        except Exception as e:
            self.customer_added.emit(False, f"خطا در ثبت مشتری: {str(e)}")