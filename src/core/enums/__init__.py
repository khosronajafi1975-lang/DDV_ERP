"""Canonical enumeration package for DDV ERP.

Every persisted value space of the system is declared exactly once in this
package.  Domain, master-data and infrastructure modules MUST import their
enumerations from here instead of declaring local copies.

Sub-modules:

* :mod:`src.core.enums.crm` -- customer, interaction, opportunity, contract.
* :mod:`src.core.enums.masterdata` -- location, unit, contact, transaction.
"""

from src.core.enums.crm import (
    ContractStatus,
    CustomerStatus,
    CustomerTier,
    CustomerType,
    InteractionType,
    OpportunityStage,
)
from src.core.enums.masterdata import (
    ContactType,
    LocationType,
    TransactionStatus,
    TransportModeCategory,
    UnitType,
)
from src.core.enums.shipment import (
    InquiryStatus,
    ShipmentOperationType,
    ShipmentStatus,
)

__all__ = [
    "ContactType",
    "ContractStatus",
    "CustomerStatus",
    "CustomerTier",
    "CustomerType",
    "InquiryStatus",
    "InteractionType",
    "LocationType",
    "OpportunityStage",
    "ShipmentOperationType",
    "ShipmentStatus",
    "TransactionStatus",
    "TransportModeCategory",
    "UnitType",
]
