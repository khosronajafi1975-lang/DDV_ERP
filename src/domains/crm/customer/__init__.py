"""Customer domain package.

Exposes the pure customer entities and the :class:`CustomerRepository`
protocol.  No ORM object ever crosses this boundary.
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
