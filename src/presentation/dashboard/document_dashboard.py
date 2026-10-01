# Path: src/presentation/dashboards/document_dashboard.py
from __future__ import annotations

import logging
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from src.infrastructure.database.lifecycle import DatabaseManager
from src.presentation.widgets.dashboard_base import BaseDashboard

logger = logging.getLogger("DDV_ERP.Presentation.DocumentDashboard")


class DocumentDashboard(BaseDashboard):
    """Document, Archiving & Template Management Dashboard (DG09).

    Manages international trade documents, invoices, proformas, certificates
    of origin, inspection certificates, and template sequence numbering.
    """

    def __init__(self, db_manager: DatabaseManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            db_manager=db_manager,
            title="مدیریت اسناد، قالب‌ها و مدارک بازرگانی",
            description="بایگانی الکترونیکی اسناد گمرکی، پکینگ‌لیست، گواهی مبدا، ثبت سفارش و سریال‌گذاری.",
            parent=parent,
        )

    def init_ui(self) -> None:
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Header Section
        header_layout = QHBoxLayout()
        title_label = QLabel(self.title)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #0F172A;")

        refresh_btn = QPushButton("بروزرسانی اسناد")
        refresh_btn.setFixedHeight(36)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #4F46E5;
                color: #FFFFFF;
                font-weight: 600;
                border-radius: 6px;
                padding: 0 16px;
            }
            QPushButton:hover { background-color: #4338CA; }
        """)
        refresh_btn.clicked.connect(self.refresh_data)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(refresh_btn)
        layout.addLayout(header_layout)

        # Document Metrics
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(16)

        self.card_total_docs = self._create_metric_card("کل اسناد بایگانی‌شده", "۰ سند", "#4F46E5")
        self.card_pending_approval = self._create_metric_card("اسناد در انتظار تایید", "۰ فقره", "#F59E0B")
        self.card_commercial_invoices = self._create_metric_card("پروفرما و فاکتور تجاری", "۰ مورد", "#10B981")
        self.card_templates_active = self._create_metric_card("قالب‌های چاپ فعال", "۰ فرم", "#64748B")

        metrics_layout.addWidget(self.card_total_docs, 0, 0)
        metrics_layout.addWidget(self.card_pending_approval, 0, 1)
        metrics_layout.addWidget(self.card_commercial_invoices, 0, 2)
        metrics_layout.addWidget(self.card_templates_active, 0, 3)
        layout.addLayout(metrics_layout)

        # Document Archive Table
        table_title = QLabel("ثبت و طبقه‌بندی مدارک بازرگانی و ترخیص")
        table_title_font = QFont()
        table_title_font.setPointSize(12)
        table_title_font.setBold(True)
        table_title.setFont(table_title_font)
        table_title.setStyleSheet("color: #334155; margin-top: 8px;")
        layout.addWidget(table_title)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "شناسه سند",
            "عنوان مدرک",
            "نوع سند / قالب",
            "پرونده / بارنامه مرتبط",
            "تاریخ ثبت",
            "وضعیت تاییدیه",
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                gridline-color: #F1F5F9;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                color: #475569;
                font-weight: 600;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E2E8F0;
            }
        """)
        layout.addWidget(self.table)
        self.root_layout.addWidget(content_widget)

    def _create_metric_card(self, title: str, value: str, accent_color: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-right: 4px solid {accent_color};
                border-radius: 6px;
                padding: 12px;
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(8, 8, 8, 8)
        card_layout.setSpacing(6)

        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("color: #64748B; font-size: 11px;")
        v_lbl = QLabel(value)
        v_font = QFont()
        v_font.setPointSize(15)
        v_font.setBold(True)
        v_lbl.setFont(v_font)
        v_lbl.setStyleSheet("color: #0F172A;")

        card_layout.addWidget(t_lbl)
        card_layout.addWidget(v_lbl)
        return card

    def refresh_data(self) -> None:
        logger.info("Refreshing DocumentDashboard archive and sequence templates...")
