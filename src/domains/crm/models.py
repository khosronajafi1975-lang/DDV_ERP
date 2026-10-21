"""CRM models facade export."""
from src.domains.crm.customer.models import Customer, CustomerContact, CustomerInteraction

__all__ = ["Customer", "CustomerContact", "CustomerInteraction"]
