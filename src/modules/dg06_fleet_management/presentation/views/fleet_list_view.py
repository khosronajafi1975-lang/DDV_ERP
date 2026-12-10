"""فهرست ناوگان روی ListWorkspace. نوار فرمان همان کلاس مشترک است."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QMessageBox, QVBoxLayout
from sqlalchemy.orm import Session

from src.infrastructure.database.engine import get_engine
from src.modules.dg06_fleet_management.presentation.views.fleet_header import FleetHeader
from src.modules.dg06_fleet_management.presentation.views.fleet_registration_form import (
    FleetRegistrationDialog,
)
from src.modules.dg06_fleet_management.viewmodel import FleetViewModel
from src.presentation.workspaces.list_workspace import ListWorkspace

_HEADERS = ["ردیف", "پلاک داخلی", "پلاک ترانزیت کشنده", "پلاک ترانزیت تریلر", "برند", "وضعیت"]


class FleetListDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("ناوگان")
        self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)
        self._records: list[dict] = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.page = ListWorkspace(
            "ناوگان",
            "وسایل نقلیه",
            "داشبورد  ›  ناوگان",
            _HEADERS,
            self,
            header=FleetHeader(self),
        )
        self.page.add_requested.connect(self._add)
        self.page.edit_requested.connect(self._edit)
        self.page.delete_requested.connect(self._delete)
        self.page.refresh_requested.connect(self.reload)
        self.page.page_changed.connect(lambda _page: self.reload())
        layout.addWidget(self.page)
        self.reload()

    def reload(self) -> None:
        try:
            with Session(get_engine()) as session:
                self._records = FleetViewModel(session).rows()
        except Exception as exc:
            self._records = []
            QMessageBox.warning(self, "ناوگان", str(exc))
        size = self.page.page_size_value()
        total = len(self._records)
        pages = max(1, (total + size - 1) // size)
        page = min(max(self.page._page, 1), pages)
        start = (page - 1) * size
        window = self._records[start:start + size]
        rows = []
        for index, record in enumerate(window, start=start + 1):
            rows.append([
                str(index),
                record["plate_number"],
                record["transit_plate_tractor"],
                record["transit_plate_trailer"],
                record["brand"],
                record["status"],
            ])
        self.page.fill(rows, status_column=5)
        self.page.set_page(page, pages, start + 1 if total else 0, start + len(window), total)
        self._window = window

    def _add(self) -> None:
        self._open()

    def _edit(self, row: int) -> None:
        if row < 0 or row >= len(getattr(self, "_window", [])):
            return
        self._open(self._window[row]["form"])

    def _open(self, record: dict | None = None) -> None:
        try:
            dialog = FleetRegistrationDialog(self, record)
            dialog.vehicle_submitted.connect(self._save)
            dialog.exec()
        except Exception as exc:
            QMessageBox.warning(self, "ناوگان", str(exc))

    def _save(self, payload: dict) -> None:
        try:
            with Session(get_engine()) as session:
                FleetViewModel(session).save(payload)
        except Exception as exc:
            QMessageBox.warning(self, "ثبت وسیله", str(exc))
            return
        self.reload()

    def _delete(self, row: int) -> None:
        if row < 0 or row >= len(getattr(self, "_window", [])):
            return
        record = self._window[row]
        answer = QMessageBox.question(self, "حذف", f"وسیلهٔ {record['plate_number']} حذف شود؟")
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            with Session(get_engine()) as session:
                FleetViewModel(session).delete(record["id"])
        except Exception as exc:
            QMessageBox.warning(self, "حذف", str(exc))
            return
        self.reload()
