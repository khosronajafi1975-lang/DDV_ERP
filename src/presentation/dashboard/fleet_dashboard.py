# Path: src/presentation/dashboards/fleet_dashboard.py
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
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.infrastructure.database.lifecycle import DatabaseManager
from src.presentation.widgets.dashboard_base import BaseDashboard

logger = logging.getLogger("DDV_ERP.Presentation.FleetDashboard")


class FleetDashboard(BaseDashboard):
    """Fleet & Carrier Management Dashboard (DG06).

    Tracks active commercial fleet units, driver assignments,
    scheduled maintenance, and real-time transit telemetry.
    """

    def __init__(self, db_manager: DatabaseManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            db_manager=db_manager,
            title="مدیریت ناوگان و تجهیزات حمل",
            description="پایش وضعیت کشنده‌ها، تریلرها، موقعیت مکانی و وضعیت فنی ناوگان ترانزیتی.",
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

        refresh_btn = QPushButton("به‌روزرسانی ناوگان")
        refresh_btn.setFixedHeight(36)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #0284C7;
                color: #FFFFFF;
                font-weight: 600;
                border-radius: 6px;
                padding: 0 16px;
            }
            QPushButton:hover { background-color: #0369A1; }
        """)
        refresh_btn.clicked.connect(self.refresh_data)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(refresh_btn)
        layout.addLayout(header_layout)

        # KPI Metric Cards
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(16)

        self.card_total_vehicles = self._create_metric_card("کل ناوگان فعال", "۰ دستگاه", "#0284C7")
        self.card_in_transit = self._create_metric_card("در حال ترانزیت مرزی", "۰ دستگاه", "#10B981")
        self.card_maintenance = self._create_metric_card("نیازمند تعمیرات / سرویس", "۰ دستگاه", "#F59E0B")
        self.card_available = self._create_metric_card("آماده بارگیری در پایانه", "۰ دستگاه", "#6366F1")

        metrics_layout.addWidget(self.card_total_vehicles, 0, 0)
        metrics_layout.addWidget(self.card_in_transit, 0, 1)
        metrics_layout.addWidget(self.card_maintenance, 0, 2)
        metrics_layout.addWidget(self.card_available, 0, 3)
        layout.addLayout(metrics_layout)

        # Fleet Telemetry & Status Table
        table_title = QLabel("وضعیت عملیاتی خودروهای سنگین و کشنده‌ها")
        table_title_font = QFont()
        table_title_font.setPointSize(12)
        table_title_font.setBold(True)
        table_title.setFont(table_title_font)
        table_title.setStyleSheet("color: #334155; margin-top: 8px;")
        layout.addWidget(table_title)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "شماره پلاک / VIN",
            "نوع تریلر / کشنده",
            "راننده مسئول",
            "موقعیت جاری",
            "بارنامه فعال",
            "وضعیت عملیات",
            "تاریخ آخرین سرویس",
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
        logger.info("Refreshing FleetDashboard telemetry and master data...")
