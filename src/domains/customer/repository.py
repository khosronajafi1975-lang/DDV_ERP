"""
Enterprise Customer Repository - Strictly Injected Session
"""

from typing import Optional, List, Sequence
from uuid import UUID
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from src.domains.customer.models import Customer

class CustomerRepository:
    def __init__(self, session: Session):
        if not isinstance(session, Session):
            raise TypeError("CustomerRepository requires an active sqlalchemy.orm.Session instance.")
        self.session = session

    def get_by_id(self, customer_id: UUID) -> Optional[Customer]:
        return self.session.get(Customer, customer_id)

    def get_by_code(self, customer_code: str) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.customer_code == customer_code)
        return self.session.execute(stmt).scalars().first()

    def search_active(self, query_str: str, limit: int = 50) -> Sequence[Customer]:
        pattern = f"%{query_str}%"
        stmt = (
            select(Customer)
            .where(
                Customer.is_active.is_(True),
                or_(
                    Customer.customer_code.ilike(pattern),
                    Customer.company_name.ilike(pattern),
                    Customer.national_id.ilike(pattern)
                )
            )
            .order_by(Customer.created_at.desc(), Customer.id.desc())
            .limit(limit)
        )
        return self.session.execute(stmt).scalars().all()

    def add(self, customer: Customer) -> Customer:
        self.session.add(customer)
        self.session.flush()
        return customer

    def update(self, customer: Customer) -> Customer:
        merged = self.session.merge(customer)
        self.session.flush()
        return merged
