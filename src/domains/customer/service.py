# -*- coding: utf-8 -*-
"""Enterprise Customer Application Service"""
from typing import Optional, Sequence, Dict, Any
from sqlalchemy.orm import Session
from src.infrastructure.database.session import session_scope
from src.domains.customer.repository import CustomerRepository
from src.domains.customer.models import Customer

class CustomerApplicationService:
    def __init__(self, session_factory=None):
        self.session_factory = session_factory or session_scope

    def get_total_count(self) -> int:
        with self.session_factory() as session:
            repo = CustomerRepository(session)
            return repo.count()

    def get_all_customers(self, limit: int = 100) -> Sequence[Customer]:
        with self.session_factory() as session:
            repo = CustomerRepository(session)
            # Detach/load fully or return results within scope
            return repo.list_all(limit=limit)

    def search_customers(self, query: str, limit: int = 50) -> Sequence[Customer]:
        with self.session_factory() as session:
            repo = CustomerRepository(session)
            return repo.search(query_str=query, limit=limit)

    def register_customer(self, data: Dict[str, Any]) -> Customer:
        with self.session_factory() as session:
            repo = CustomerRepository(session)
            
            # Check duplicate customer_code if provided
            code = data.get("customer_code")
            if code and repo.get_by_code(code):
                raise ValueError(f"مشتری با کد '{code}' قبلاً ثبت شده است.")

            customer = repo.create(**data)
            session.commit()
            session.refresh(customer)
            return customer
