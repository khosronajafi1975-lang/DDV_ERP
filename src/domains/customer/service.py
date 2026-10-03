"""
Customer Application Service - Transaction Boundary & Facade
"""

from typing import Optional, Sequence
from uuid import UUID
from src.infrastructure.database.session import DatabaseSessionManager, get_session_manager
from src.domains.customer.repository import CustomerRepository
from src.domains.customer.models import Customer

class CustomerApplicationService:
    def __init__(self, session_manager: Optional[DatabaseSessionManager] = None):
        self.session_manager = session_manager or get_session_manager()

    def find_customers(self, search_text: str, limit: int = 50) -> Sequence[Customer]:
        with self.session_manager.session_scope() as session:
            repo = CustomerRepository(session)
            return repo.search_active(search_text, limit=limit)

    def get_customer_details(self, customer_id: UUID) -> Optional[Customer]:
        with self.session_manager.session_scope() as session:
            repo = CustomerRepository(session)
            return repo.get_by_id(customer_id)

    def create_customer(self, customer_data: dict) -> Customer:
        with self.session_manager.session_scope() as session:
            repo = CustomerRepository(session)
            customer = Customer(**customer_data)
            return repo.add(customer)
