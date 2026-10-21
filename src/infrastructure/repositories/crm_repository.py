# =====================================================================
# DDV_ERP Industrial System - CRM Synchronous Repository
# =====================================================================

from typing import List, Optional
from decimal import Decimal
from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session

from src.infrastructure.database.models.crm import (
    Customer, CustomerInteraction, SalesOpportunity, CustomerContract
)


class CustomerRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self.session.get(Customer, customer_id)

    def get_by_code(self, customer_code: str) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.customer_code == customer_code)
        return self.session.scalars(stmt).first()

    def list_all(self, skip: int = 0, limit: int = 100, search: Optional[str] = None) -> List[Customer]:
        stmt = select(Customer)
        if search:
            search_pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Customer.name.ilike(search_pattern),
                    Customer.customer_code.ilike(search_pattern),
                    Customer.phone.ilike(search_pattern),
                    Customer.national_id.ilike(search_pattern),
                )
            )
        stmt = stmt.offset(skip).limit(limit).order_by(Customer.id.desc())
        return list(self.session.scalars(stmt).all())

    def create(self, **kwargs) -> Customer:
        customer = Customer(**kwargs)
        self.session.add(customer)
        self.session.commit()
        self.session.refresh(customer)
        return customer

    def update(self, customer_id: int, **kwargs) -> Optional[Customer]:
        customer = self.get_by_id(customer_id)
        if not customer:
            return None
        for key, value in kwargs.items():
            if hasattr(customer, key):
                setattr(customer, key, value)
        self.session.commit()
        self.session.refresh(customer)
        return customer

    def delete(self, customer_id: int) -> bool:
        customer = self.get_by_id(customer_id)
        if not customer:
            return False
        self.session.delete(customer)
        self.session.commit()
        return True

    def count(self) -> int:
        return self.session.scalar(select(func.count(Customer.id))) or 0
