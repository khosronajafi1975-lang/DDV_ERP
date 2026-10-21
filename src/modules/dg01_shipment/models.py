# -*- coding: utf-8 -*-
"""DG-01 Shipment Management - Database Models.

Contains full operational entities for shipment cases, customer reference,
cargo dimensions, and shipment documents.
Refactored in Task-001 to inherit from the unified declarative Base.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship

# ارث‌بری از Base مشترک و واحد معماری پروژه
from src.infrastructure.database.base import Base


class MasterCustomer(Base):
    __tablename__ = 'md_customers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_code = Column(String(50), unique=True, index=True)
    company_name = Column(String(200), nullable=False)
    owner_name = Column(String(150))
    is_active = Column(Boolean, default=True)


class ShipmentCase(Base):
    __tablename__ = 'dg01_shipment_cases'

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_number = Column(String(50), unique=True, index=True)      # SF-1404-00387
    inquiry_number = Column(String(50), index=True)                 # INQ-1404-0128
    assigned_user = Column(String(100))                             # مسئول پرونده
    creation_date = Column(String(50))                              # تاریخ ایجاد شمسی
    
    # اطلاعات مشتری و قرارداد
    customer_code = Column(String(50))
    customer_name = Column(String(200))
    cargo_owner = Column(String(200))
    operation_type = Column(String(50))                             # صادرات / واردات
    transport_mode = Column(String(50))                             # دریایی / هوایی / زمینی
    shipping_term = Column(String(50))                              # FCL / LCL
    vehicle_type = Column(String(100))                              # کشتی کانتینری
    incoterm = Column(String(20))                                   # CIF
    status = Column(String(50), default="در حال ثبت")
    
    # اطلاعات فنی کالا
    commercial_name = Column(String(150))                           # Lupolen
    goods_description_fa = Column(String(255))
    goods_description_en = Column(String(255))
    hs_code = Column(String(50))
    approx_cbm = Column(Float, default=0.0)
    package_type = Column(String(50))
    imo_class = Column(String(20))
    net_weight = Column(Float, default=0.0)
    unit_measure = Column(Float, default=0.0)
    currency = Column(String(10), default="USD")
    invoice_value = Column(Float, default=0.0)
    requires_license = Column(Boolean, default=False)
    
    # خدمات لجستیکی
    service_pickup = Column(Boolean, default=False)
    service_delivery = Column(Boolean, default=False)
    service_import_clearance = Column(Boolean, default=False)
    service_export_clearance = Column(Boolean, default=False)
    service_insurance = Column(Boolean, default=False)
    service_inspection = Column(Boolean, default=False)
    service_labeling = Column(Boolean, default=False)
    service_branding = Column(Boolean, default=False)
    service_tir = Column(Boolean, default=False)
    service_carnet = Column(Boolean, default=False)
    service_dangerous = Column(Boolean, default=False)
    service_reefer = Column(Boolean, default=False)
    is_stackable = Column(Boolean, default=True)
    
    # کالای خطرناک (ADR)
    adr_imo_class = Column(String(20))
    adr_packing_group = Column(String(20))
    adr_technical_name = Column(String(150))
    adr_un_number = Column(String(20))
    adr_proper_shipping_name = Column(String(150))
    adr_msds_file = Column(String(255))
    
    # قیمت هدف مشتری
    target_price = Column(Float, default=0.0)
    target_currency = Column(String(10), default="USD")
    price_source_desc = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # ارتباط با جداول اقلام ابعاد و اسناد
    dimensions = relationship("ShipmentDimensionItem", back_populates="shipment", cascade="all, delete-orphan")
    documents = relationship("ShipmentDocumentItem", back_populates="shipment", cascade="all, delete-orphan")


class ShipmentDimensionItem(Base):
    __tablename__ = 'dg01_shipment_dimensions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    shipment_id = Column(Integer, ForeignKey('dg01_shipment_cases.id'))
    row_no = Column(Integer)
    package_type = Column(String(50))
    length_cm = Column(Float, default=0.0)
    width_cm = Column(Float, default=0.0)
    height_cm = Column(Float, default=0.0)
    quantity = Column(Integer, default=1)
    unit_name = Column(String(20), default="عدد")
    unit_cbm = Column(Float, default=0.0)
    total_cbm = Column(Float, default=0.0)
    volumetric_weight_air = Column(Float, default=0.0)
    volumetric_weight_road = Column(Float, default=0.0)

    shipment = relationship("ShipmentCase", back_populates="dimensions")


class ShipmentDocumentItem(Base):
    __tablename__ = 'dg01_shipment_documents'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    shipment_id = Column(Integer, ForeignKey('dg01_shipment_cases.id'))
    doc_title = Column(String(150))
    file_name = Column(String(200))
    file_size = Column(String(50))
    upload_date = Column(String(50))

    shipment = relationship("ShipmentCase", back_populates="documents")
