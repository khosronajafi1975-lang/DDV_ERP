"""
DDV_ERP - Fleet Vehicle compatibility export (DG06)

The live table dg06_fleet_vehicles is owned exclusively by
src.modules.dg06_fleet_management.models.FleetVehicleModel.
This module must not declare another ORM class with that table name.
"""

from __future__ import annotations

from src.modules.dg06_fleet_management.models import FleetVehicleModel

FleetVehicle = FleetVehicleModel

__all__ = ["FleetVehicle", "FleetVehicleModel"]
