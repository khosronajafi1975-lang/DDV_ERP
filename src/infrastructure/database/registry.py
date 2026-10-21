# src/infrastructure/database/registry.py
"""
DDV_ERP Database Model Registry - Robust Implementation
Handles dynamic registration of modules with path verification.
"""

from __future__ import annotations

import importlib
import logging
import os
from typing import List

from src.infrastructure.database.base import Base

logger = logging.getLogger("DDV_ERP.DatabaseRegistry")

# Define all potential modules
REGISTERED_MODULE_PATHS: List[str] = [
    "src.masterdata.base.enums",
    "src.masterdata.base.lookups",
    "src.masterdata.base.units",
    "src.masterdata.finance.accounts",
    "src.masterdata.finance.banks",
    "src.masterdata.finance.cost_centers",
    "src.masterdata.finance.currencies",
    "src.masterdata.finance.payment_methods",
    "src.masterdata.finance.tax_codes",
    "src.masterdata.geography.countries",
    "src.masterdata.geography.provinces",
    "src.masterdata.geography.cities",
    "src.masterdata.geography.ports",
    "src.masterdata.geography.borders",
    "src.masterdata.geography.airports",
    "src.masterdata.geography.rail_terminals",
    "src.masterdata.geography.customs",
    "src.masterdata.geography.zones",
    "src.masterdata.geography.zipcodes",
    "src.masterdata.logistics.cargo_types",
    "src.masterdata.logistics.container_types",
    "src.masterdata.logistics.currencies",
    "src.masterdata.logistics.dangerous_goods",
    "src.masterdata.logistics.exchange_rates",
    "src.masterdata.logistics.hs_codes",
    "src.masterdata.logistics.incoterms",
    "src.masterdata.logistics.iso_tanks",
    "src.masterdata.logistics.operation_types",
    "src.masterdata.logistics.package_types",
    "src.masterdata.logistics.shipment_types",
    "src.masterdata.logistics.temperatures",
    "src.masterdata.logistics.trailer_types",
    "src.masterdata.logistics.transport_modes",
    "src.masterdata.logistics.units",
    "src.masterdata.logistics.vehicle_types",
    "src.masterdata.organization.companies",
    "src.masterdata.organization.company_types",
    "src.masterdata.organization.departments",
    "src.masterdata.organization.job_titles",
    "src.masterdata.organization.languages",
    "src.masterdata.organization.permissions",
    "src.masterdata.organization.roles",
    "src.masterdata.numbering.sequences",
    "src.masterdata.templates.document_templates",
    "src.masterdata.validators.master_validators",
    
    # Active Modules (Check existence before import)
    "src.modules.dg01_shipment_management.models",
    "src.modules.dg02_customer_management.models",
    "src.modules.dg03_partner_management.models",
    
    # Legacy Infrastructure
    "src.infrastructure.database.models.crm",
]

def _check_module_exists(module_path: str) -> bool:
    """Verifies if the module path exists on filesystem relative to project root."""
    parts = module_path.split('.')
    # بررسی فایل .py مستقیم یا دایرکتوری پکیج (دارای __init__.py یا ماژول دایرکتوری)
    file_path = os.path.join(*parts) + ".py"
    dir_path = os.path.join(*parts)
    package_init_path = os.path.join(*parts, "__init__.py")
    
    return os.path.exists(file_path) or os.path.exists(package_init_path) or os.path.isdir(dir_path)

def _safe_import(module_path: str):
    """Safely import a module only if it exists."""
    if not _check_module_exists(module_path):
        logger.debug("Skipping non-existent module: %s", module_path)
        return None
        
    try:
        mod = importlib.import_module(module_path)
        return mod
    except Exception as e:
        logger.error("Error loading module '%s': %s", module_path, e)
        return None

def register_models() -> Base:
    """Imports all validated database models."""
    loaded_count = 0
    for path in REGISTERED_MODULE_PATHS:
        if _safe_import(path):
            loaded_count += 1
            
    logger.info("DatabaseRegistry: Successfully registered %d models.", loaded_count)
    return Base
