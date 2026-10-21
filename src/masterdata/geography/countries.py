"""Master Data — countries compatibility façade.

The canonical ``Country`` entity lives in
:mod:`src.masterdata.geography.core_models`; this module only re-exports it
so that legacy import paths keep working without duplicating the ORM
definition.
"""

from src.masterdata.geography.core_models import Country

__all__ = ["Country"]
