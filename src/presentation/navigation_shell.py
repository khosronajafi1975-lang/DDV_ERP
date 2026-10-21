"""
???? ?????? ? ????? ???? ?????? D.D.Vala ERP
????? ?? ???????????? ??????? ???? ?????? (v1.0.0-PROD-CANONICAL)
???????? ???? ?? ?? ???? ??????? DG01 ?? DG21? ?????????? ??? ? ?????? ???????.
"""

from __future__ import annotations

import importlib
import inspect
import logging
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.infrastructure.database import DatabaseManager

logger = logging.getLogger("DDV_ERP.NavigationShell")

MODULE_REGISTRY: dict[str, dict[str, str]] = {
    "DG01": {
        "title": "?????? ??????? ? ?????? ???",
        "module": "src.modules.dg01_shipment.views",
        "class": "ShipmentManagementView",
    },
    "DG02": {
        "title": "?????? ??????? ? ?????",
        "module": "src.modules.dg02_customer_management.presentation.views.dg02_dashboard_view",
        "class": "DG02CustomerManagementView",
    },
    "DG03": {
        "title": "?????? ???? ? ?????????",
        "module": "src.modules.dg03_partners_agents.presentation.views.dg03_dashboard_view",
        "class": "DG03PartnersAgentsView",
    },
    "DG04": {
        "title": "?????? ??? ? ?????????",
        "module": "src.modules.dg04_transport_logistics.presentation.views.dg04_dashboard_view",
        "class": "DG04TransportLogisticsView",
    },
    "DG05": {
        "title": "?????? ??? ? ????",
        "module": "src.modules.dg05_cargo_goods.presentation.views.dg05_dashboard_view",
        "class": "DG05CargoGoodsView",
    },
    "DG06": {
        "title": "?????? ?????? ? ???????",
        "module": "src.modules.dg06_fleet_management.presentation.views.dg06_dashboard_view",
        "class": "DG06FleetManagementView",
    },
    "DG07": {
        "title": "?????? ????????",
        "module": "src.modules.dg07_driver_management.presentation.views.dg07_dashboard_view",
        "class": "DG07DriverManagementView",
    },
    "DG08": {
        "title": "????? ? ???? ?????",
        "module": "src.modules.dg08_customs_clearance.presentation.views.dg08_dashboard_view",
        "class": "DG08CustomsClearanceView",
    },
    "DG09": {
        "title": "????? ? ??????? ??????????",
        "module": "src.modules.dg09_documents_correspondence.presentation.views.dg09_dashboard_view",
        "class": "DG09DocumentsCorrespondenceView",
    },
    "DG10": {
        "title": "???????? ???? ? ????? ??",
        "module": "src.modules.dg10_financial_accounting.presentation.views.dg10_dashboard_view",
        "class": "DG10FinancialAccountingView",
    },
    "DG11": {
        "title": "?????????? ? ???????",
        "module": "src.modules.dg11_treasury_management.presentation.views.dg11_dashboard_view",
        "class": "DG11TreasuryView",
    },
    "DG12": {
        "title": "???? ? ????",
        "module": "src.modules.dg12_bank_and_currency.presentation.views.dg12_dashboard_view",
        "class": "DG12BankCurrencyView",
    },
    "DG13": {
        "title": "???????? ? ???????? ????",
        "module": "src.modules.dg13_reports_management.presentation.views.dg13_dashboard_view",
        "class": "DG13ReportsView",
    },
    "DG14": {
        "title": "??? ????? ? ????? ????",
        "module": "src.modules.dg14_bi_management.presentation.views.dg14_dashboard_view",
        "class": "DG14BIView",
    },
    "DG15": {
        "title": "?????? ? ?????? ???????",
        "module": "src.modules.dg15_tracking_management.presentation.views.dg15_dashboard_view",
        "class": "DG15DashboardView",
    },
    "DG16": {
        "title": "??????? ? ???????",
        "module": "src.modules.dg16_notifications_tasks.presentation.views.dg16_dashboard_view",
        "class": "DG16NotificationsTasksDashboardView",
    },
    "DG17": {
        "title": "?????? ???? ? ???????",
        "module": "src.modules.dg17_search_management.presentation.views.dg17_dashboard_view",
        "class": "DG17SearchManagementDashboardView",
    },
    "DG18": {
        "title": "?????? ?????? ? ???????",
        "module": "src.modules.dg18_access_management.presentation.views.dg18_dashboard_view",
        "class": "DG18AccessManagementDashboardView",
    },
    "DG19": {
        "title": "??????? ? ???????? ?????",
        "module": "src.modules.dg19_system_settings.presentation.views.dg19_dashboard_view",
        "class": "DG19SystemSettingsDashboardView",
    },
    "DG20": {
        "title": "????? ????????? ? ???????????",
        "module": "src.modules.dg20_foreign_relations.presentation.views.dg20_dashboard_view",
        "class": "DG20ForeignRelationsDashboardView",
    },
    "DG21": {
        "title": "??????? ?????? ???? ? ????????",
        "module": "src.modules.dg21_management_dashboard.presentation.views.dg21_dashboard_view",
        "class": "DashboardManagementView",
    },
}


def instantiate_view(
    cls: type,
    db_manager: Optional[DatabaseManager] = None,
    parent: Optional[QWidget] = None,
) -> Optional[QWidget]:
    """?????????? ???? ????? ?? ???? ?????????? ?????? ? ????? ??????? ???? ??? ?????"""
    try:
        sig = inspect.signature(cls.__init__)
        params = sig.parameters
        kwargs: dict[str, object] = {}

        if "parent" in params:
            kwargs["parent"] = parent
        if "db_manager" in params:
            kwargs["db_manager"] = db_manager
        elif "db" in params:
            kwargs["db"] = db_manager

        return cls(**kwargs)
    except Exception as e:
        logger.error(f"??? ?? ????? ??? {cls.__name__}: {e}")
        try:
            return cls(parent)
        except Exception:
            try:
                return cls()
            except Exception as final_e:
                logger.critical(f"???? ???? ?? ?????????? {cls.__name__}: {final_e}")
                return None


class PlaceholderPage(QWidget):
    """???? ?????? ??? ? ???? ?? ????? ??? ????? ?????? ???????? ???"""

    def __init__(
        self,
        module_name: str,
        description: str = "?? ??? ????? ?? ??????????? ? ????????? ?????...",
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel(module_name, self)
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #F8FAFC;")

        desc = QLabel(description, self)
        desc.setFont(QFont("Segoe UI", 11))
        desc.setStyleSheet("color: #94A3B8; margin-top: 8px;")

        layout.addWidget(title)
        layout.addWidget(desc)


class DashboardShell(QWidget):
    """
    ????? ???? ????? D.D.Vala ERP ???? ???? ????? ????? ??????? ???????? ????????? ? ??????? ????????.
    """

    def __init__(self, db_manager: Optional[DatabaseManager] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self._nav_buttons: dict[str, QPushButton] = {}
        self._views_cache: dict[str, QWidget] = {}

        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._setup_ui()
        self.navigate("dashboard")

    def _setup_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ???? ?????? ????? (Header)
        self.header = self._build_top_header()
        root_layout.addWidget(self.header)

        # ???? ???? (??????? ??? ???? + ???? ?????? ??? ??)
        body = QWidget(self)
        body.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self._stack = QStackedWidget(body)
        self._stack.setStyleSheet("background-color: #0B132B;")
        self._stack.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        sidebar = self._build_sidebar()

        # ?????? ?? ???? ??? ???? ?? ??: ??????? ?? ????? ????? ?? ??
        body_layout.addWidget(sidebar)
        body_layout.addWidget(self._stack, stretch=1)

        root_layout.addWidget(body, stretch=1)

    def _build_top_header(self) -> QWidget:
        header = QFrame(self)
        header.setFixedHeight(56)
        header.setStyleSheet(
            """
            QFrame {
                background-color: #0E1A38;
                border-bottom: 1px solid #1E293B;
            }
            """
        )

        layout = QHBoxLayout(header)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(12)
        layout.setDirection(QHBoxLayout.Direction.RightToLeft)

        # ??? ????: ????? ?????????
        right_box = QHBoxLayout()
        right_box.setSpacing(10)

        title_lbl = QLabel("?????? ?????? ??????? ? ?????? ????????? | D.D.Vala ERP", header)
        title_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #FFFFFF; border: none;")

        right_box.addWidget(title_lbl)

        # ??? ??: ????? ????? ? ?????? ????
        left_box = QHBoxLayout()
        left_box.setSpacing(14)

        user_lbl = QLabel("???? ????? (????? ????)", header)
        user_lbl.setFont(QFont("Segoe UI", 9))
        user_lbl.setStyleSheet("color: #94A3B8; border: none;")

        status_badge = QLabel("? ????", header)
        status_badge.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        status_badge.setStyleSheet("color: #10B981; border: none;")

        left_box.addWidget(status_badge)
        left_box.addWidget(user_lbl)

        layout.addLayout(right_box)
        layout.addStretch()
        layout.addLayout(left_box)

        return header

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame(self)
        sidebar.setFixedWidth(270)
        sidebar.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        sidebar.setStyleSheet(
            """
            QFrame {
                background-color: #0F3260;
                border-left: 1px solid #1E3A5F;
            }
            """
        )

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ????? ? ????? ???????
        brand_frame = QFrame(sidebar)
        brand_frame.setFixedHeight(68)
        brand_frame.setStyleSheet("background-color: #0A2342; border-bottom: 1px solid #1E3A5F;")
        brand_layout = QVBoxLayout(brand_frame)
        brand_layout.setContentsMargins(14, 8, 14, 8)
        brand_layout.setSpacing(2)

        brand_title = QLabel("D.D.Vala ERP", brand_frame)
        brand_title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        brand_title.setStyleSheet("color: #FFFFFF; border: none;")
        brand_title.setAlignment(Qt.AlignmentFlag.AlignRight)

        brand_sub = QLabel("??? ? ??? ?????????? ????????? ????", brand_frame)
        brand_sub.setFont(QFont("Segoe UI", 8))
        brand_sub.setStyleSheet("color: #93C5FD; border: none;")
        brand_sub.setAlignment(Qt.AlignmentFlag.AlignRight)

        brand_layout.addWidget(brand_title)
        brand_layout.addWidget(brand_sub)
        layout.addWidget(brand_frame)

        # ?????? ???? ???????? ?? ??? ????????? ?????????? ?? ?????
        scroll = QScrollArea(sidebar)
        scroll.setWidgetResizable(True)
        scroll.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        scroll.setStyleSheet(
            """
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                border: none;
                background-color: #0A2342;
                width: 12px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #1E40AF;
                min-height: 25px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #3B82F6;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            """
        )
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        menu_container = QWidget()
        menu_container.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        menu_container.setStyleSheet("background: transparent;")
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setContentsMargins(6, 8, 6, 8)
        menu_layout.setSpacing(2)

        # ?. ???? ??????? ?????? ????
        btn_dash = self._create_nav_button("dashboard", "??", "??????? ?????? ???????")
        menu_layout.addWidget(btn_dash)

        # ?. ????? ???????? ???????? DG01 ?? DG21
        for dg_code, info in MODULE_REGISTRY.items():
            btn = self._create_nav_button(dg_code, "??", f"{dg_code} - {info['title']}")
            menu_layout.addWidget(btn)

        menu_layout.addStretch()
        scroll.setWidget(menu_container)
        layout.addWidget(scroll, stretch=1)

        return sidebar

    def _create_nav_button(self, route_key: str, icon_symbol: str, label_text: str) -> QPushButton:
        btn = QPushButton(f"  {icon_symbol}   {label_text}")
        btn.setFixedHeight(38)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFont(QFont("Segoe UI", 9))
        btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        btn.setStyleSheet(
            """
            QPushButton {
                color: #CBD5E1;
                background-color: transparent;
                border: none;
                border-radius: 4px;
                text-align: right;
                padding-right: 12px;
                padding-left: 8px;
            }
            QPushButton:hover {
                background-color: #1E293B;
                color: #FFFFFF;
            }
            QPushButton:checked {
                background-color: #1E40AF;
                color: #FFFFFF;
                font-weight: bold;
                border-right: 3px solid #60A5FA;
            }
            """
        )
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.clicked.connect(lambda: self.navigate(route_key))
        self._nav_buttons[route_key] = btn
        return btn

    def navigate(self, route: str) -> None:
        """????? ????? ?? ???? ???? ??? ????? ?? ?????? ??? ???????? ??????? ? ????? ???? ??????????"""
        if route in self._nav_buttons:
            self._nav_buttons[route].setChecked(True)

        if route in self._views_cache:
            target_widget = self._views_cache[route]
            self._stack.setCurrentWidget(target_widget)
            return

        new_view: Optional[QWidget] = None

        if route == "dashboard":
            try:
                from src.modules.dg21_management_dashboard.presentation.views.dg21_dashboard_view import (
                    DashboardManagementView,
                )
                new_view = instantiate_view(DashboardManagementView, db_manager=self.db_manager, parent=self._stack)
            except Exception as e:
                logger.error(f"??? ?? ???????? DashboardManagementView: {e}")
                new_view = None

            if new_view is None:
                new_view = PlaceholderPage(
                    module_name="??????? ??????? ???????",
                    description="?? ??? ?????????? ??????? ???? ??????.",
                    parent=self._stack,
                )
        elif route in MODULE_REGISTRY:
            reg = MODULE_REGISTRY[route]
            mod_path = reg["module"]
            cls_name = reg["class"]
            title = reg["title"]

            try:
                mod = importlib.import_module(mod_path)
                view_cls = getattr(mod, cls_name, None)
                if view_cls is not None:
                    new_view = instantiate_view(view_cls, db_manager=self.db_manager, parent=self._stack)
            except Exception as ex:
                logger.warning(f"??? ????? ???????? ????? {route} ({mod_path}): {ex}")
                new_view = None

            if new_view is None:
                new_view = PlaceholderPage(
                    module_name=f"{route} - {title}",
                    description=f"????? {route} ?? ??? ????? ?? ???????? ??????? ???.",
                    parent=self._stack,
                )

        if new_view is not None:
            new_view.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            self._views_cache[route] = new_view
            self._stack.addWidget(new_view)
            self._stack.setCurrentWidget(new_view)
            logger.info(f"?????? ?? {route} ?? ?????? ????? ??.")
