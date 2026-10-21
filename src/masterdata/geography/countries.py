"""
Master Data - Countries Module Proxy.

Path: src/masterdata/geography/countries.py

This module re-exports the canonical Country entity from core_models to prevent
SQLAlchemy metadata collisions while preserving import stability.
"""

from src.masterdata.geography.core_models import Country

__all__ = ["Country"]
