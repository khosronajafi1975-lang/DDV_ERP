# -*- coding: utf-8 -*-
from typing import List, Optional
from sqlalchemy.orm import Session
from src.domains.customer.models import Customer
from src.infrastructure.database.base import Base

class CustomerRepository:
    def __init__(self, session_factory=None, db_manager=None):
        self.session_factory = session_factory
        if db_manager and hasattr(db_manager, "session_factory"):
            self.session_factory = db_manager.session_factory
            if hasattr(db_manager, "engine") and db_manager.engine:
                Base.metadata.create_all(bind=db_manager.engine, tables=[Customer.__table__])

    def get_session(self) -> Session:
        if self.session_factory:
            return self.session_factory()
        raise RuntimeError("Database session factory is not configured.")

    def list_all(self) -> List[Customer]:
        with self.get_session() as session:
            return session.query(Customer).order_by(Customer.id.desc()).all()

    def create(self, **kwargs) -> Customer:
        with self.get_session() as session:
            customer = Customer(**kwargs)
            session.add(customer)
            session.commit()
            session.refresh(customer)
            return customer

    def count(self) -> int:
        with self.get_session() as session:
            return session.query(Customer).count()