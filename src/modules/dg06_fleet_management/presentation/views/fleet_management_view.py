from __future__ import annotations

from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QSpinBox,
    QDoubleSpinBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QGroupBox,
)

from src.core.identifiers import GUID
from src.modules.dg06_fleet_management.models import FleetVehicleModel
from src.modules.dg06_fleet_management.viewmodel import FleetViewModel
from src.modules.dg06_fleet_management.service import FleetService
from src.modules.dg06_fleet_management.repository import FleetRepository
from src.infrastructure.database.session import session_scope, DatabaseSessionManager
from src.presentation.styles.theme import resolve_ui_font, theme
from src.modules.dg06_fleet_management.presentation.views.fleet_list_view import FleetListView
from src.modules.dg06_fleet_management.presentation.views.fleet_registration_form import FleetRegistrationForm


class FleetManagementView(QWidget):
    """
    نمای عملیاتی و تعاملی مدیریت اطلاعات ناوگان متصل به پایگاه‌داده.
    امکان ایجاد خودکار ViewModel در صورت فراخوانی بدون پارامتر را فراهم می‌کند.
    """

    def __init__(self, viewmodel: Optional[FleetViewModel] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        if viewmodel is None:
            # ایجاد نشست پایگاه‌داده پیش‌فرض در صورت صدا زدن از رانر پنجره
            manager = DatabaseSessionManager()
            session = manager.get_scoped_session()
            service = FleetService(session)
            self.viewmodel = FleetViewModel(service)
        else:
            self.viewmodel = viewmodel

        self._init_ui()
        self._bind_signals()
        self.viewmodel.load_vehicles()

    def _init_ui(self) -> None:
        p = theme.palette
        s = theme.spacing
        r = theme.radius
        typo = theme.typography

        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setFont(resolve_ui_font(typo.body))
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(s.lg, s.lg, s.lg, s.lg)
        main_layout.setSpacing(s.lg)

        form_group = QGroupBox("ثبت وسیله نقلیه جدید در ناوگان")
        grid_layout = QGridLayout(form_group)
        grid_layout.setSpacing(s.md)

        grid_layout.addWidget(QLabel("شماره پلاک:"), 0, 0)
        self.txt_plate = QLineEdit()
        self.txt_plate.setPlaceholderText("مثال: ۱۲ع۳۴۵-ایران۱۱")
        grid_layout.addWidget(self.txt_plate, 0, 1)

        grid_layout.addWidget(QLabel("نوع وسیله:"), 0, 2)
        self.cmb_vehicle_type = QComboBox()
        self.cmb_vehicle_type.addItems([
            "کشنده (Tractor Unit)",
            "تریلر چادری (Curtainsider)",
            "تریلر کفی (Flatbed)",
            "کامیون یخچال‌دار (Reefer)",
            "کمپرسی (Tipper)",
            "تانکر حمل مایعات (Tanker)",
            "کامیونت (Light Truck)",
        ])
        grid_layout.addWidget(self.cmb_vehicle_type, 0, 3)

        grid_layout.addWidget(QLabel("برند:"), 1, 0)
        self.txt_brand = QLineEdit()
        self.txt_brand.setPlaceholderText("مثال: ولوو (Volvo)")
        grid_layout.addWidget(self.txt_brand, 1, 1)

        grid_layout.addWidget(QLabel("مدل:"), 1, 2)
        self.txt_model = QLineEdit()
        self.txt_model.setPlaceholderText("مثال: FH500")
        grid_layout.addWidget(self.txt_model, 1, 3)

        grid_layout.addWidget(QLabel("سال ساخت:"), 2, 0)
        self.spn_year = QSpinBox()
        self.spn_year.setRange(1370, 1420)
        self.spn_year.setValue(1402)
        grid_layout.addWidget(self.spn_year, 2, 1)

        grid_layout.addWidget(QLabel("ظرفیت (تن):"), 2, 2)
        self.spn_capacity = QDoubleSpinBox()
        self.spn_capacity.setRange(0.5, 120.0)
        self.spn_capacity.setSingleStep(0.5)
        self.spn_capacity.setValue(24.0)
        grid_layout.addWidget(self.spn_capacity, 2, 3)

        grid_layout.addWidget(QLabel("شناسه GPS:"), 3, 0)
        self.txt_gps = QLineEdit()
        self.txt_gps.setPlaceholderText("اختیاری - کد ردیاب")
        grid_layout.addWidget(self.txt_gps, 3, 1)

        grid_layout.addWidget(QLabel("توضیحات:"), 3, 2)
        self.txt_notes = QLineEdit()
        self.txt_notes.setPlaceholderText("اختیاری - مشخصات فنی")
        grid_layout.addWidget(self.txt_notes, 3, 3)

        self.btn_submit = QPushButton("ثبت و ذخیره در ناوگان")
        self.btn_submit.setStyleSheet(
            f"font-weight: bold; background-color: {p.blue_600}; color: {p.text_inverse}; "
            f"padding: {s.xs}px {s.lg}px; border-radius: {r.sm}px; border: none;"
        )
        grid_layout.addWidget(self.btn_submit, 4, 3, Qt.AlignmentFlag.AlignLeft)

        main_layout.addWidget(form_group)

        table_header_layout = QHBoxLayout()
        lbl_list = QLabel("فهرست ناوگان فعال")
        lbl_list.setStyleSheet(
            f"font-size: {typo.subtitle}px; font-weight: bold; color: {p.text_primary};"
        )
        table_header_layout.addWidget(lbl_list)
        table_header_layout.addStretch()

        self.btn_refresh = QPushButton("بازخوانی داده‌ها")
        table_header_layout.addWidget(self.btn_refresh)
        main_layout.addLayout(table_header_layout)

        self.tbl_vehicles = QTableWidget()
        self.tbl_vehicles.setColumnCount(8)
        self.tbl_vehicles.setHorizontalHeaderLabels([
            "شناسه پایگاه (UUIDv7)",
            "شماره پلاک",
            "نوع وسیله",
            "برند و مدل",
            "سال ساخت",
            "ظرفیت (تن)",
            "وضعیت",
            "شناسه GPS",
        ])
        self.tbl_vehicles.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_vehicles.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        main_layout.addWidget(self.tbl_vehicles)

    def _bind_signals(self) -> None:
        self.btn_submit.clicked.connect(self._open_fleet_registration)
        self.btn_refresh.clicked.connect(self.viewmodel.load_vehicles)
        self.viewmodel.vehicles_loaded.connect(self._render_table_rows)
        self.viewmodel.vehicle_registered.connect(self._on_registration_success)
        self.viewmodel.operation_failed.connect(self._show_error_dialog)

    def _on_submit_clicked(self) -> None:
        self.viewmodel.register_vehicle(
            plate_number=self.txt_plate.text(),
            vehicle_type=self.cmb_vehicle_type.currentText(),
            brand=self.txt_brand.text(),
            model=self.txt_model.text(),
            model_year=self.spn_year.value(),
            capacity_tons=self.spn_capacity.value(),
            gps_device_id=self.txt_gps.text() if self.txt_gps.text().strip() else None,
            notes=self.txt_notes.text() if self.txt_notes.text().strip() else None,
        )

    def _on_registration_success(self, vehicle: FleetVehicleModel) -> None:
        QMessageBox.information(
            self,
            "ثبت موفق",
            f"وسیله نقلیه با پلاک {vehicle.plate_number} و شناسه یکتای {vehicle.id} با موفقیت در پایگاه داده ذخیره شد.",
        )
        self._clear_form()

    def _clear_form(self) -> None:
        self.txt_plate.clear()
        self.txt_brand.clear()
        self.txt_model.clear()
        self.txt_gps.clear()
        self.txt_notes.clear()
        self.spn_capacity.setValue(24.0)
        self.spn_year.setValue(1402)

    def _render_table_rows(self, vehicles: list) -> None:
        self.tbl_vehicles.setRowCount(0)
        for row_index, vehicle in enumerate(vehicles):
            self.tbl_vehicles.insertRow(row_index)

            id_item = QTableWidgetItem(str(vehicle.id))
            id_item.setFlags(id_item.flags() ^ Qt.ItemFlag.ItemIsEditable)
            self.tbl_vehicles.setItem(row_index, 0, id_item)

            self.tbl_vehicles.setItem(row_index, 1, QTableWidgetItem(str(vehicle.plate_number)))
            self.tbl_vehicles.setItem(row_index, 2, QTableWidgetItem(str(vehicle.vehicle_type)))
            self.tbl_vehicles.setItem(
                row_index,
                3,
                QTableWidgetItem(f"{vehicle.brand} - {vehicle.model}"),
            )
            self.tbl_vehicles.setItem(row_index, 4, QTableWidgetItem(str(vehicle.model_year)))
            self.tbl_vehicles.setItem(row_index, 5, QTableWidgetItem(str(vehicle.capacity_tons)))

            status_item = QTableWidgetItem(str(vehicle.status))
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_vehicles.setItem(row_index, 6, status_item)

            gps_text = vehicle.gps_device_id if vehicle.gps_device_id else "ثبت نشده"
            self.tbl_vehicles.setItem(row_index, 7, QTableWidgetItem(gps_text))

    def _show_error_dialog(self, message: str) -> None:
        QMessageBox.critical(self, "خطای عملیاتی", message)

    def _open_fleet_registration(self) -> None:
        dialog = FleetRegistrationForm(self)
        dialog.exec()
