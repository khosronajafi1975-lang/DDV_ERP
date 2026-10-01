# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

def _create_placeholder(title_text: str):
    def factory(db_manager=None, parent=None):
        widget = QWidget(parent)
        widget.setStyleSheet("background-color: #F8FAFC;")
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl = QLabel(f"ماژول عملیاتی: {title_text}\n(در حال اتصال به سیستم)")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #64748B; font-size: 16px; font-weight: bold;")
        layout.addWidget(lbl)
        return widget
    return factory

# ایمپورت امن کلاس ویو مشتری
try:
    from src.presentation.views.customer_view import CustomerManagementView as CustomerView
except ImportError:
    try:
        from src.presentation.views.customer_view import CustomerView
    except ImportError:
        CustomerView = _create_placeholder("مدیریت مشتریان")

# ایمپورت امن داشبورد اصلی
try:
    from src.presentation.views.main_dashboard import MainDashboardView
except ImportError:
    try:
        from src.presentation.views.main_dashboard_view import MainDashboardView
    except ImportError:
        MainDashboardView = _create_placeholder("داشبورد اصلی")

# ساختار صحیح رجیستری (مفرد و زوج مشخص)
VIEW_REGISTRY = {
    "dashboard": MainDashboardView,
    "crm_customers": CustomerView,
    "financial": _create_placeholder("مدیریت مالی"),
    "inventory": _create_placeholder("مدیریت انبار"),
    "hr": _create_placeholder("منابع انسانی")
}

MODULE_REGISTRY = VIEW_REGISTRY

__all__ = ["VIEW_REGISTRY", "MODULE_REGISTRY", "CustomerView", "MainDashboardView"]
