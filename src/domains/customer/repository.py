# -*- coding: utf-8 -*-
"""Enterprise Customer Repository - Strictly Injected Session"""
from typing import Optional, Sequence
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session
from src.domains.customer.models import Customer

class CustomerRepository:
    def __init__(self, session: Session):
        if not isinstance(session, Session):
            raise TypeError("CustomerRepository requires an active sqlalchemy.orm.Session instance.")
        self.session = session

    def count(self) -> int:
        stmt = select(func.count(Customer.id))
        return self.session.execute(stmt).scalar() or 0

    def list_all(self, limit: int = 100) -> Sequence[Customer]:
        stmt = select(Customer).order_by(Customer.id.desc()).limit(limit)
        return self.session.execute(stmt).scalars().all()

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self.session.get(Customer, customer_id)

    def get_by_code(self, customer_code: str) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.customer_code == customer_code)
        return self.session.execute(stmt).scalars().first()

    def search(self, query_str: str, limit: int = 50) -> Sequence[Customer]:
        pattern = f"%{query_str}%"
        stmt = (
            select(Customer)
            .where(
                or_(
                    Customer.customer_code.ilike(pattern),
                    Customer.company_name.ilike(pattern),
                    Customer.contact_person.ilike(pattern)
                )
            )
            .order_by(Customer.id.desc())
            .limit(limit)
        )
        return self.session.execute(stmt).scalars().all()

    def create(self, **kwargs) -> Customer:
        customer = Customer(**kwargs)
        self.session.add(customer)
        self.session.flush()
        return customer
