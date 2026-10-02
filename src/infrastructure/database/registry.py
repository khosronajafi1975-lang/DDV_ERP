# D:\DDV_ERP\src\infrastructure\database\registry.py

import logging
from src.infrastructure.database.base import Base

# Tier-1 and Core Master Data Modules
from src.masterdata.base import lookups, units
from src.masterdata.finance import (
    accounts,
    banks,
    cost_centers,
    currencies as fin_currencies,
    payment_methods,
    tax_codes,
)
from src.masterdata.geography import (
    airports,
    borders,
    cities,
    core_models as geo_core,
    countries,
    customs,
    ports,
    provinces,
    rail_terminals,
    zipcodes,
    zones,
)
from src.masterdata.logistics import (
    cargo_types,
    container_types,
    core_models as log_core,
    currencies as log_currencies,
    dangerous_goods,
    exchange_rates,
    hs_codes,
    incoterms,
    iso_tanks,
    operation_types,
    package_types,
    shipment_types,
    temperatures,
    trailer_types,
    transport_modes,
    units as log_units,
    vehicle_types,
)
from src.masterdata.numbering import sequences
from src.masterdata.organization import (
    companies,
    company_types,
    departments,
    job_titles,
    languages,
    permissions,
    roles,
)
from src.masterdata.templates import document_templates
from src.masterdata.validators import master_validators

logger = logging.getLogger(__name__)


def register_models() -> None:
    """Registers all declarative ORM models by importing their module definitions.

    Ensures that Base.metadata contains complete DDL mappings for
    Finance, Logistics, Geography, Organization, and Numbering domains.
    """
    _ = (
        Base,
        lookups,
        units,
        accounts,
        banks,
        cost_centers,
        fin_currencies,
        payment_methods,
        tax_codes,
        airports,
        borders,
        cities,
        geo_core,
        countries,
        customs,
        ports,
        provinces,
        rail_terminals,
        zipcodes,
        zones,
        cargo_types,
        container_types,
        log_core,
        log_currencies,
        dangerous_goods,
        exchange_rates,
        hs_codes,
        incoterms,
        iso_tanks,
        operation_types,
        package_types,
        shipment_types,
        temperatures,
        trailer_types,
        transport_modes,
        log_units,
        vehicle_types,
        sequences,
        companies,
        company_types,
        departments,
        job_titles,
        languages,
        permissions,
        roles,
        document_templates,
        master_validators,
    )
    logger.debug("All master data models registered successfully on Base.metadata.")
