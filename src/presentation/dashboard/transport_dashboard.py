# Path: src/presentation/dashboards/transport_dashboard.py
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

logger = logging.getLogger("DDV_ERP.Presentation.TransportDashboard")


class TransportDashboard(BaseDashboard):
    """Transport & Shipment Management Dashboard (DG04).

    Multimodal shipment operations, bills of lading, customs clearance
    manifests, and container transit tracking.
    """

    def __init__(self, db_manager: DatabaseManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            db_manager=db_manager,
            title="عملیات حمل‌ونقل بین‌المللی و ترخیص",
            description="رهگیری محموله‌های دریایی، ریلی، جاده‌ای و هوایی به همراه وضعیت اظهارنامه‌ها.",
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

        refresh_btn = QPushButton("بازخوانی بارنامه‌ها")
        refresh_btn.setFixedHeight(36)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                font-weight: 600;
                border-radius: 6px;
                padding: 0 16px;
            }
            QPushButton:hover { background-color: #1D4ED8; }
        """)
        refresh_btn.clicked.connect(self.refresh_data)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(refresh_btn)
        layout.addLayout(header_layout)

        # Shipping & Manifest Metrics
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(16)

        self.card_active_bol = self._create_metric_card("بارنامه‌های فعال (B/L)", "۰ فقره", "#2563EB")
        self.card_customs_clearance = self._create_metric_card("در حال تشریفات گمرکی", "۰ کوتاژ", "#D97706")
        self.card_port_operations = self._create_metric_card("تخلیه / بارگیری در بنادر", "۰ TEU", "#0D9488")
        self.card_delivered = self._create_metric_card("ترخیص قطعی شده این ماه", "۰ پرونده", "#16A34A")

        metrics_layout.addWidget(self.card_active_bol, 0, 0)
        metrics_layout.addWidget(self.card_customs_clearance, 0, 1)
        metrics_layout.addWidget(self.card_port_operations, 0, 2)
        metrics_layout.addWidget(self.card_delivered, 0, 3)
        layout.addLayout(metrics_layout)

        # Manifests and Cargo Table
        table_title = QLabel("فهرست محموله‌ها و مانیفست‌های ترانزیتی فعال")
        table_title_font = QFont()
        table_title_font.setPointSize(12)
        table_title_font.setBold(True)
        table_title.setFont(table_title_font)
        table_title.setStyleSheet("color: #334155; margin-top: 8px;")
        layout.addWidget(table_title)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "شماره بارنامه / B/L",
            "روش حمل",
            "مبدا / گمرک ورودی",
            "مقصد نهایی",
            "نوع بسته / کانتینر",
            "کوتاژ گمرکی",
            "وضعیت ترخیص",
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
        logger.info("Refreshing TransportDashboard active cargo and customs manifests...")
