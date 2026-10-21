# -*- coding: utf-8 -*-
"""
src/presentation/view_loader.py
Generic, dynamic view loader and instantiator for DDV_ERP modules (DG01..DG21).
Canonical package: src.modules
"""
from __future__ import annotations

import importlib
import inspect
import logging
import pkgutil
from typing import Any, Dict, List, Optional, Tuple, Type

from PySide6.QtWidgets import QWidget

logger = logging.getLogger("DDV_ERP.Presentation.ViewLoader")

# مسیر بسته کانونی ماژول‌های سیستم
MODULES_PKG = "src.modules"

# کش کلاسی برای جلوگیری از پردازش مکرر پکیج‌ها
_class_cache: dict[tuple[tuple[str, ...], tuple[str, ...]], Optional[Type[QWidget]]] = {}
_module_names_cache: list[str] = []


def _get_available_modules() -> list[str]:
    """استخراج و کش کردن کلیه ماژول‌های موجود در دایرکتوری کانونی src.modules"""
    global _module_names_cache
    if _module_names_cache:
        return _module_names_cache

    try:
        pkg = importlib.import_module(MODULES_PKG)
    except Exception as e:
        logger.error(f"[ViewLoader] خطا در ایمپورت پکیج ریشه {MODULES_PKG}: {e}")
        return []

    names: list[str] = []
    if hasattr(pkg, "__path__"):
        for _, modname, _ in pkgutil.walk_packages(pkg.__path__, MODULES_PKG + "."):
            names.append(modname)

    _module_names_cache = names
    return _module_names_cache


def resolve_view_class(
    *aliases: str,
    module_hints: tuple[str, ...] = (),
) -> Optional[Type[QWidget]]:
    """
    یافتن کلاس ویجت مربوطه از پکیج‌های src.modules بر اساس نام‌های مستعار و پسوند ماژول‌ها.
    
    :param aliases: لیست اسامی کلاس کاندید (مانند 'CustomerView', 'CustomerManagementMainView')
    :param module_hints: هینت‌های نام ماژول (مانند 'dg02_customer_management.main_view')
    :return: کلاس QWidget در صورت کشف، یا None
    """
    key = (aliases, tuple(module_hints))
    if key in _class_cache:
        return _class_cache[key]

    all_modules = _get_available_modules()

    # اولویت‌بندی بر اساس هینت‌های مشخص شده
    ordered_modules: list[str] = []
    for hint in module_hints:
        for m in all_modules:
            if m.endswith(hint) and m not in ordered_modules:
                ordered_modules.append(m)

    # افزودن مابقی ماژول‌ها در ادامه صف
    for m in all_modules:
        if m not in ordered_modules:
            ordered_modules.append(m)

    for mod_name in ordered_modules:
        try:
            mod = importlib.import_module(mod_name)
        except Exception as e:
            logger.debug(f"[ViewLoader] عدم امکان ایمپورت {mod_name}: {e}")
            continue

        for alias in aliases:
            cls = getattr(mod, alias, None)
            if cls is not None and isinstance(cls, type) and issubclass(cls, QWidget):
                _class_cache[key] = cls
                logger.info(f"[ViewLoader] کلاس کشف شد: {alias} -> {mod_name}.{alias}")
                return cls

    _class_cache[key] = None
    logger.warning(f"[ViewLoader] کلاس با نام‌های {aliases} در پکیج‌های کانونی یافت نشد.")
    return None


def instantiate_view(
    view_class: Type[QWidget],
    db_manager: Optional[Any] = None,
    parent: Optional[QWidget] = None,
    **extra_kwargs: Any,
) -> Optional[QWidget]:
    """
    نمونه‌سازی امن کلاس ویجت همراه با بازرسی امضای سازنده (__init__) و تزریق خودکار وابستگی‌ها.
    """
    if not issubclass(view_class, QWidget):
        logger.error(f"[ViewLoader] کلاس {view_class.__name__} مشتق از QWidget نیست.")
        return None

    sig = inspect.signature(view_class.__init__)
    params = sig.parameters

    kwargs: dict[str, Any] = {}

    if "db_manager" in params and db_manager is not None:
        kwargs["db_manager"] = db_manager
    elif "session_factory" in params and db_manager is not None and hasattr(db_manager, "session_factory"):
        kwargs["session_factory"] = db_manager.session_factory

    if "parent" in params:
        kwargs["parent"] = parent

    for k, v in extra_kwargs.items():
        if k in params:
            kwargs[k] = v

    try:
        instance = view_class(**kwargs)
        return instance
    except TypeError as e:
        logger.warning(f"[ViewLoader] سازنده با آرگومان‌های تعیین شده با شکست مواجه شد ({e})، تلاش برای ایجاد نمونه خام...")
        try:
            return view_class()
        except Exception as fallback_err:
            logger.error(f"[ViewLoader] خطای بحرانی در ایجاد نمونه کلاس {view_class.__name__}: {fallback_err}")
            return None
    except Exception as e:
        logger.error(f"[ViewLoader] خطای پیش‌بینی نشده در نمونه‌سازی {view_class.__name__}: {e}")
        return None
