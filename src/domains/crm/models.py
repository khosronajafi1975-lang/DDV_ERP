"""CRM domain package.

The CRM domain is ORM-free: it only exposes the pure entities and the
repository protocol declared in :mod:`src.domains.crm.customer.models`.
"""

from src.domains.crm.customer.models import (
    CustomerContactEntity,
    CustomerEntity,
    CustomerInteractionEntity,
    CustomerRepository,
)

__all__ = [
    "CustomerContactEntity",
    "CustomerEntity",
    "CustomerInteractionEntity",
    "CustomerRepository",
]
