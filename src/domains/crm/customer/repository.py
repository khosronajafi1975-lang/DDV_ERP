"""Customer repository implementation for dg02 module."""
from typing import List, Optional, Dict, Any, Union
from sqlalchemy.orm import Session
from src.domains.crm.customer.models import Customer, CustomerContact, CustomerInteraction


class CustomerRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, customer_or_data: Union[Customer, Dict[str, Any]]) -> Customer:
        if isinstance(customer_or_data, dict):
            c = Customer(**customer_or_data)
        else:
            c = customer_or_data
        self.session.add(c)
        self.session.commit()
        self.session.refresh(c)
        return c

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        c = self.session.query(Customer).filter(Customer.id == customer_id).first()
        if c and not c.is_active:
            return None
        return c

    def get_by_national_id(self, national_id: str) -> Optional[Customer]:
        return self.session.query(Customer).filter(Customer.national_id == national_id).first()

    def list_customers(
        self,
        search: Optional[str] = None,
        customer_type: Optional[str] = None,
        tier: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Customer]:
        q = self.session.query(Customer).filter(Customer.is_active == True)
        if search:
            q = q.filter(Customer.name.like(f"%{search}%"))
        if customer_type:
            q = q.filter(Customer.customer_type == customer_type)
        if tier:
            q = q.filter(Customer.tier == tier)
        if status:
            q = q.filter(Customer.status == status)
        return q.offset(offset).limit(limit).all()

    def update(self, customer_id: int, updates: Dict[str, Any]) -> Optional[Customer]:
        c = self.session.query(Customer).filter(Customer.id == customer_id).first()
        if c:
            for k, v in updates.items():
                setattr(c, k, v)
            self.session.commit()
            self.session.refresh(c)
        return c

    def soft_delete(self, customer_id: int) -> bool:
        c = self.session.query(Customer).filter(Customer.id == customer_id).first()
        if c:
            c.is_active = False
            self.session.commit()
            return True
        return False

    def add_contact(self, customer_id: int, contact_data: Dict[str, Any]) -> CustomerContact:
        contact = CustomerContact(customer_id=customer_id, **contact_data)
        self.session.add(contact)
        self.session.commit()
        self.session.refresh(contact)
        return contact

    def add_interaction(self, customer_id: int, interaction_data: Dict[str, Any]) -> CustomerInteraction:
        interaction = CustomerInteraction(customer_id=customer_id, **interaction_data)
        self.session.add(interaction)
        self.session.commit()
        self.session.refresh(interaction)
        return interaction
