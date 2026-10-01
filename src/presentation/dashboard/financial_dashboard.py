# Path: src/presentation/dashboards/financial_dashboard.py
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

logger = logging.getLogger("DDV_ERP.Presentation.FinancialDashboard")


class FinancialDashboard(BaseDashboard):
    """Financial & Accounting Dashboard (DG10).

    Multi-currency general ledger summaries, exchange rates,
    accounts receivable/payable, and customs tariff settlements.
    """

    def __init__(self, db_manager: DatabaseManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            db_manager=db_manager,
            title="عملیات مالی، ارزی و حسابداری",
            description="تراز کل، اسناد دریافتنی/پرداختنی، تسعیر ارز و صورت‌حساب‌های خدمات بازرگانی.",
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

        refresh_btn = QPushButton("بروزرسانی تراز مالی")
        refresh_btn.setFixedHeight(36)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #059669;
                color: #FFFFFF;
                font-weight: 600;
                border-radius: 6px;
                padding: 0 16px;
            }
            QPushButton:hover { background-color: #047857; }
        """)
        refresh_btn.clicked.connect(self.refresh_data)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(refresh_btn)
        layout.addLayout(header_layout)

        # Quick Actions Toolbar
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)
        action_buttons = [
            ("سند حسابداری جدید", "#2563EB"),
            ("تراز آزمایشی", "#475569"),
            ("تسعیر ارز", "#475569"),
            ("دفتر روزنامه", "#475569"),
        ]
        for title, bg_color in action_buttons:
            btn = QPushButton(title)
            btn.setFixedHeight(36)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {bg_color};
                    color: #FFFFFF;
                    font-weight: 500;
                    border-radius: 6px;
                    padding: 0 14px;
                    font-size: 12px;
                }}
                QPushButton:hover {{
                    opacity: 0.9;
                }}
            """)
            actions_layout.addWidget(btn)
        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        # Financial Metrics
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(16)

        self.card_total_receivable = self._create_metric_card("مطالبات تجاری (IRR)", "۰", "#10B981")
        self.card_total_payable = self._create_metric_card("بدهی‌های ارزی (USD/EUR)", "۰", "#EF4444")
        self.card_customs_deposit = self._create_metric_card("سپرده‌های گمرکی و حقوق ورودی", "۰", "#F59E0B")
        self.card_forex_balance = self._create_metric_card("مانده تسعیر ارز جاری", "۰", "#6366F1")

        metrics_layout.addWidget(self.card_total_receivable, 0, 0)
        metrics_layout.addWidget(self.card_total_payable, 0, 1)
        metrics_layout.addWidget(self.card_customs_deposit, 0, 2)
        metrics_layout.addWidget(self.card_forex_balance, 0, 3)
        layout.addLayout(metrics_layout)

        # Transaction and Journal Table
        table_title = QLabel("آخرین اسناد حسابداری و گردش‌های ارزی")
        table_title_font = QFont()
        table_title_font.setPointSize(12)
        table_title_font.setBold(True)
        table_title.setFont(table_title_font)
        table_title.setStyleSheet("color: #334155; margin-top: 8px;")
        layout.addWidget(table_title)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "شماره سند",
            "کد حساب / سرفصل",
            "شرح تراکنش",
            "مبلغ بدهکار / بستانکار",
            "ارز پایه",
            "وضعیت قطعی",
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
        logger.info("Refreshing FinancialDashboard ledger balances and currency rates...")
