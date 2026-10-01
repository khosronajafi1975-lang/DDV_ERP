# -*- coding: utf-8 -*-
from __future__ import annotations

import inspect
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QStackedWidget, QLabel, QPushButton, QFrame, QScrollArea, QSizePolicy
)
from src.presentation.views import VIEW_REGISTRY

class SidebarButton(QPushButton):
    def __init__(self, text: str, module_id: str, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self.module_id = module_id
        self.setCheckable(True)
        self.setAutoExclusive(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(40)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setStyleSheet("""
            QPushButton {
                text-align: right;
                padding-right: 14px;
                font-size: 13px;
                font-weight: 500;
                color: #94A3B8;
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 6px;
            }
            QPushButton:hover {
                color: #FFFFFF;
                background-color: #1E293B;
            }
            QPushButton:checked {
                color: #38BDF8;
                background-color: #0F172A;
                border: 1px solid #0284C7;
                font-weight: 600;
            }
        """)

class DashboardShell(QMainWindow):
    def __init__(self, db_manager=None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self.setWindowTitle("سامانه یکپارچه مدیریت سازمانی و لجستیک | D.D.Vala ERP")
        self.resize(1366, 820)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._buttons: dict[str, SidebarButton] = {}
        self._views: dict[str, QWidget] = {}
        self._init_ui()

    def _init_ui(self) -> None:
        central_widget = QWidget(self)
        central_widget.setStyleSheet("background-color: #0B0F19; color: #F8FAFC;")
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("background-color: #0F172A; border-left: 1px solid #1E293B;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 16, 12, 16)
        sidebar_layout.setSpacing(8)

        brand_lbl = QLabel("D.D.Vala ERP")
        brand_lbl.setStyleSheet("color: #38BDF8; font-size: 18px; font-weight: bold; padding: 4px;")
        brand_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(brand_lbl)

        sub_lbl = QLabel("سیستم جامع اطلاعاتی")
        sub_lbl.setStyleSheet("color: #64748B; font-size: 11px; margin-bottom: 12px;")
        sub_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(sub_lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(4)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("background-color: #0B0F19;")

        first_module_id: str | None = None
        for module_id, (title, view_class) in VIEW_REGISTRY.items():
            if first_module_id is None:
                first_module_id = module_id

            btn = SidebarButton(title, module_id)
            btn.clicked.connect(lambda checked=False, mid=module_id: self.navigate_to(mid))
            scroll_layout.addWidget(btn)
            self._buttons[module_id] = btn

            try:
                sig = inspect.signature(view_class.__init__)
                params = sig.parameters
                accepts_kwargs = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
                if "db_manager" in params or accepts_kwargs:
                    view_instance = view_class(db_manager=self.db_manager)
                else:
                    view_instance = view_class()
            except Exception:
                try:
                    view_instance = view_class()
                except Exception as ex:
                    view_instance = QLabel(f"خطا در بارگذاری ماژول {title}:\n{str(ex)}")
                    view_instance.setAlignment(Qt.AlignmentFlag.AlignCenter)

            self.stacked_widget.addWidget(view_instance)
            self._views[module_id] = view_instance

        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        sidebar_layout.addWidget(scroll)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.stacked_widget, 1)

        if first_module_id:
            self.navigate_to(first_module_id)

    def navigate_to(self, module_id: str) -> None:
        if module_id in self._views:
            self.stacked_widget.setCurrentWidget(self._views[module_id])
            if module_id in self._buttons:
                self._buttons[module_id].setChecked(True)