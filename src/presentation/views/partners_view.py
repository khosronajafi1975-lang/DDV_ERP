"""
Partners and Agents Management View (DG-03)
Industrial Desktop UI for D.D.Vala ERP System
"""

from __future__ import annotations
from typing import Dict, Any, List

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QScrollArea, QMessageBox
)
from PySide6.QtGui import QFont, QCursor

PARTNER_SUBMODULES: List[Dict[str, Any]] = [
    {"code": "01", "id": "business_partners", "title": "شرکای تجاری", "desc": "مدیریت اطلاعات شرکای تجاری داخلی و خارجی", "icon": "👥"},
    {"code": "02", "id": "agents", "title": "نمایندگان", "desc": "مدیریت نمایندگان فروش و خدمات در کشورها و مناطق مختلف", "icon": "🚩"},
    {"code": "03", "id": "forwarders", "title": "کارگزاران و فورواردرها", "desc": "مدیریت کارگزاران حمل و نقل و فورواردرهای بین‌المللی", "icon": "🌐"},
    {"code": "04", "id": "shipping_lines", "title": "خطوط حمل و نقل", "desc": "مدیریت خطوط کشتیرانی، هوایی، ریلی و جاده‌ای", "icon": "🚢"},
    {"code": "05", "id": "partner_companies", "title": "شرکت‌های همکار", "desc": "مدیریت شرکت‌های همکار در زنجیره حمل و اجرا", "icon": "🤝"},
    {"code": "06", "id": "agency_network", "title": "شبکه نمایندگی", "desc": "مدیریت ساختار شبکه نمایندگی و پوشش جغرافیایی", "icon": "🕸️"},
    {"code": "07", "id": "contracts_agreements", "title": "قراردادها و توافقنامه‌ها", "desc": "ثبت و مدیریت قراردادها و توافقنامه‌های همکاری", "icon": "📝"},
    {"code": "08", "id": "partner_evaluation", "title": "ارزیابی عملکرد شرکا", "desc": "ارزیابی عملکرد شرکا و نمایندگان بر اساس KPI", "icon": "📈"},
    {"code": "09", "id": "commissions", "title": "کمیسیون و پورسانت", "desc": "تعریف و محاسبه کمیسیون و پورسانت شرکا / نمایندگان", "icon": "٪"},
    {"code": "10", "id": "partner_credit_rating", "title": "اعتبارسنجی شرکا", "desc": "اعتبارسنجی و رتبه‌بندی شرکا و نمایندگان", "icon": "🛡️"},
    {"code": "11", "id": "partner_documents", "title": "اسناد و مدارک شرکا", "desc": "مدیریت مدارک، مجوزها و اسناد شرکا و نمایندگان", "icon": "📁"},
    {"code": "12", "id": "partner_settlements", "title": "پرداخت‌ها به شرکا", "desc": "مدیریت پرداخت‌ها، تسویه حساب‌ها و حساب شرکا", "icon": "💲"},
    {"code": "13", "id": "communications", "title": "ارتباطات و مکاتبات", "desc": "مدیریت مکاتبات، ایمیل‌ها و اطلاعیه‌های مرتبط با شرکا", "icon": "✉️"},
    {"code": "14", "id": "collaboration_leads", "title": "فرصت‌های همکاری", "desc": "ثبت و پیگیری فرصت‌های همکاری جدید", "icon": "🎯"},
    {"code": "15", "id": "partner_bi_reports", "title": "گزارش‌ها و تحلیل‌ها", "desc": "گزارش‌ها و تحلیل‌های جامع از عملکرد شرکا و نمایندگان", "icon": "📊"},
]

class PartnerSubmoduleCard(QFrame):
    clicked = Signal(str)

    def __init__(self, data: Dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.submodule_id = data["id"]
        self._init_ui(data)

    def _init_ui(self, data: Dict[str, Any]) -> None:
        self.setFixedHeight(120)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet("""
            PartnerSubmoduleCard {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
            }
            PartnerSubmoduleCard:hover {
                background-color: #f8fafc;
                border: 1.5px solid #3b82f6;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        arrow_lbl = QLabel("⟨")
        arrow_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        arrow_lbl.setStyleSheet("color: #3b82f6; background: transparent;")
        layout.addWidget(arrow_lbl)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        text_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        title_lbl = QLabel(data["title"])
        title_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #1e293b; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)

        desc_lbl = QLabel(data["desc"])
        desc_lbl.setFont(QFont("Segoe UI", 9))
        desc_lbl.setStyleSheet("color: #64748b; background: transparent;")
        desc_lbl.setWordWrap(True)
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)

        text_layout.addWidget(title_lbl)
        text_layout.addWidget(desc_lbl)
        layout.addLayout(text_layout, 1)

        right_panel = QVBoxLayout()
        right_panel.setSpacing(4)
        right_panel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        code_lbl = QLabel(data["code"])
        code_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        code_lbl.setStyleSheet("""
            background-color: #eff6ff;
            color: #1d4ed8;
            border-radius: 6px;
            padding: 2px 6px;
        """)
        code_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel(data["icon"])
        icon_lbl.setFont(QFont("Segoe UI", 16))
        icon_lbl.setStyleSheet("background: transparent;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        right_panel.addWidget(code_lbl)
        right_panel.addWidget(icon_lbl)
        layout.addLayout(right_panel)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.submodule_id)
        super().mousePressEvent(event)

class PartnersView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background-color: #f1f5f9; border: none;")

        container = QWidget()
        container.setStyleSheet("background-color: #f1f5f9;")
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(28, 24, 28, 28)
        container_layout.setSpacing(18)

        # Header
        header_card = QFrame()
        header_card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffffff, stop:1 #eff6ff);
                border: 1px solid #dbeafe;
                border-radius: 14px;
            }
        """)
        hl = QHBoxLayout(header_card)
        hl.setContentsMargins(24, 18, 24, 18)

        title_box = QVBoxLayout()
        title_box.setSpacing(6)
        main_title = QLabel("مدیریت شرکا و نمایندگان - DG03 ⟨")
        main_title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        main_title.setStyleSheet("color: #1e3a8a; background: transparent;")

        breadcrumb = QLabel("داشبورد  >  DG03 - مدیریت شرکا و نمایندگان")
        breadcrumb.setFont(QFont("Segoe UI", 9))
        breadcrumb.setStyleSheet("color: #64748b; background: transparent;")

        title_box.addWidget(main_title)
        title_box.addWidget(breadcrumb)
        hl.addLayout(title_box)
        hl.addStretch()

        hero_icon = QLabel("🤝")
        hero_icon.setFont(QFont("Segoe UI", 36))
        hero_icon.setStyleSheet("background: transparent;")
        hl.addWidget(hero_icon)

        container_layout.addWidget(header_card)

        # Info Box
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #f0fdf4;
                border: 1px solid #bbf7d0;
                border-radius: 10px;
            }
        """)
        il = QHBoxLayout(info_frame)
        il.setContentsMargins(16, 12, 16, 12)
        il.setSpacing(10)

        info_icon = QLabel("ℹ️")
        info_icon.setStyleSheet("background: transparent; font-size: 14px;")
        info_text = QLabel("این بخش شامل مدیریت اطلاعات شرکا، نمایندگان، کارگزاران، خطوط حمل و نقل، شرکت‌های همکار و شبکه نمایندگی در داخل و خارج از کشور می‌باشد.")
        info_text.setFont(QFont("Segoe UI", 9, QFont.Weight.Medium))
        info_text.setStyleSheet("color: #166534; background: transparent;")

        il.addWidget(info_icon)
        il.addWidget(info_text)
        il.addStretch()
        container_layout.addWidget(info_frame)

        # Submodules Title
        sub_title = QLabel("زیر مجموعه‌ها")
        sub_title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        sub_title.setStyleSheet("color: #0f172a; margin-top: 6px; margin-bottom: 2px;")
        container_layout.addWidget(sub_title)

        # 3-column Grid
        grid_layout = QGridLayout()
        grid_layout.setSpacing(16)
        cols = 3
        for index, item in enumerate(PARTNER_SUBMODULES):
            row = index // cols
            col = index % cols
            card = PartnerSubmoduleCard(item)
            card.clicked.connect(self._on_submodule_clicked)
            grid_layout.addWidget(card, row, col)

        container_layout.addLayout(grid_layout)
        container_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _on_submodule_clicked(self, submodule_id: str) -> None:
        target = next((item for item in PARTNER_SUBMODULES if item["id"] == submodule_id), None)
        title = target["title"] if target else submodule_id
        QMessageBox.information(
            self,
            "ماژول شرکا و نمایندگان",
            f"ورود به بخش «{title}» با موفقیت فراخوانی شد.\nامکانات تکمیلی این زیرماژول در پایگاه داده فعال است.",
            QMessageBox.StandardButton.Ok
        )