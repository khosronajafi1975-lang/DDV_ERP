"""فهرست رانندگان روی صفحه مشترک."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QComboBox, QDialog, QFrame, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.infrastructure.database.engine import get_engine
from src.masterdata.logistics.equipment import EquipmentType
from src.modules.dg07_driver_management.models import DriverModel, DriverVehicleLink
from src.modules.dg07_driver_management.presentation.views.driver_header import DriverHeader
from src.modules.dg07_driver_management.presentation.views.driver_registration_form import DriverRegistrationDialog
from src.presentation.workspaces.list_workspace import FilterBar, ListWorkspace

_PAGE_ONE = [
    "ردیف", "کد راننده", "نام و نام خانوادگی", "کد ملی", "شماره پاسپورت",
    "انقضای پاسپورت", "نوع تجهیزات", "ناوگان", "تلفن", "محل سکونت",
    "وضعیت", "تاریخ استخدام", "پوشش", "شرکت پوشش",
]
_PAGE_TWO = [
    "ردیف", "نام و نام خانوادگی", "گواهینامه بین‌المللی", "انقضای بین‌المللی",
    "گواهینامه داخلی", "نوع داخلی", "انقضای داخلی", "مالک", "راننده",
    "مجوزها", "مجوز موردی", "نام پیوست", "وضعیت", "توضیحات",
]


def _session() -> Session:
    return Session(get_engine())


def _insert_after(anchor, widget) -> None:
    parent = anchor.parentWidget()
    layout = parent.layout() if parent is not None else None
    if layout is None:
        return
    for index in range(layout.count()):
        item = layout.itemAt(index)
        if item is not None and item.widget() is anchor:
            layout.insertWidget(index + 1, widget)
            return
        child = item.layout() if item is not None else None
        if child is not None:
            for inner in range(child.count()):
                nested = child.itemAt(inner)
                if nested is not None and nested.widget() is anchor:
                    child.insertWidget(inner + 1, widget)
                    return


def _equipment_labels(session: Session) -> dict[str, str]:
    rows = session.scalars(select(EquipmentType).where(EquipmentType.is_active.is_(True)))
    return {row.code: row.name_fa for row in rows}


def _fleet_links(session: Session) -> tuple[dict[str, str], dict[str, tuple[list[str], str]]]:
    """پلاک پیش‌فرض و شناسه ناوگان‌های فعال هر راننده."""
    from src.modules.dg06_fleet_management.models import FleetVehicleModel

    rows = session.execute(
        select(DriverVehicleLink, FleetVehicleModel.plate_number)
        .join(FleetVehicleModel, FleetVehicleModel.id == DriverVehicleLink.vehicle_id)
        .where(
            DriverVehicleLink.is_deleted.is_(False),
            FleetVehicleModel.is_deleted.is_(False),
        )
    ).all()
    plates: dict[str, str] = {}
    links: dict[str, tuple[list[str], str]] = {}
    for link, plate in rows:
        driver_key = str(link.driver_id)
        vehicle_key = str(link.vehicle_id)
        chosen, primary = links.get(driver_key, ([], ""))
        if vehicle_key not in chosen:
            chosen.append(vehicle_key)
        if link.is_primary:
            primary = vehicle_key
            plates[driver_key] = plate or ""
        links[driver_key] = (chosen, primary)
    return plates, links


def _save_links(session: Session, driver_id, vehicle_ids: list[str], primary_id: str) -> None:
    selected = [str(item) for item in vehicle_ids]
    existing = list(session.scalars(
        select(DriverVehicleLink).where(
            DriverVehicleLink.driver_id == driver_id,
            DriverVehicleLink.is_deleted.is_(False),
        )
    ))
    kept: set[str] = set()
    for link in existing:
        vehicle_key = str(link.vehicle_id)
        if vehicle_key not in selected:
            link.is_deleted = True
            continue
        kept.add(vehicle_key)
        link.is_primary = vehicle_key == primary_id
    for vehicle_key in selected:
        if vehicle_key in kept:
            continue
        session.add(DriverVehicleLink(
            driver_id=driver_id,
            vehicle_id=vehicle_key,
            is_primary=vehicle_key == primary_id,
        ))


class DriverListDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("مدیریت رانندگان")
        self.resize(1280, 760)
        self._all: list[DriverModel] = []
        self._labels: dict[str, str] = {}
        self._plates: dict[str, str] = {}
        self._links: dict[str, tuple[list[str], str]] = {}
        self._page = 1
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.page = ListWorkspace(
            "رانندگان",
            "مدیریت اطلاعات رانندگان ناوگان",
            "داشبورد  ›  مدیریت رانندگان  ›  رانندگان",
            _PAGE_ONE,
            self,
            header=DriverHeader(self),
        )
        self.filters = FilterBar(self.page.filter_layout)
        self.scope = QComboBox()
        self.scope.addItems([
            "همه", "شماره کد راننده", "نام و نام خانوادگی", "کد ملی",
            "شماره تلفن", "شماره پاسپورت", "شماره ناوگان متصل",
        ])
        _insert_after(self.filters.search, self.scope)
        self.portrait = QLabel("تصویر راننده")
        self.portrait.setFixedSize(110, 140)
        self.portrait.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.portrait.setStyleSheet(
            "QLabel { background:#f8fafc; color:#64748b; border:1px dashed #94a3b8; border-radius:10px; }"
        )
        self.page.filter_layout.insertWidget(0, self.portrait)
        self.detail = QFrame()
        self.detail.setVisible(False)
        self.detail.setStyleSheet("QFrame { background:white; border:1px solid #e2e8f0; border-radius:12px; }")
        detail_row = QHBoxLayout(self.detail)
        self.detail_photo = QLabel("بدون تصویر")
        self.detail_photo.setFixedSize(110, 140)
        self.detail_photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.detail_text = QLabel()
        self.detail_text.setWordWrap(True)
        self.detail_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        detail_row.addWidget(self.detail_photo)
        detail_row.addWidget(self.detail_text, 1)
        root = self.page.layout()
        for index in range(root.count()):
            item = root.itemAt(index)
            if item is not None and item.widget() is self.page.table:
                root.insertWidget(index, self.detail)
                break
        self.view_button = QPushButton("نمایش")
        _insert_after(self.page.edit_button, self.view_button)
        self.view_button.clicked.connect(self._view)
        self.page.table.itemSelectionChanged.connect(self._paint_portrait)
        layout.addWidget(self.page)
        self.page.add_requested.connect(lambda: self._open())
        self.page.edit_requested.connect(self._edit)
        self.page.view_requested.connect(self._view_row)
        self.page.delete_requested.connect(self._delete)
        self.page.refresh_requested.connect(self.reload)
        self.page.page_changed.connect(self._move)
        self.page.back_button.clicked.connect(self.reject)
        self._sheet = 0
        self._sheet_button = self.page.add_button.__class__("ستون‌های صفحه بعد")
        self.page.filter_layout.addWidget(self._sheet_button)
        self._sheet_button.clicked.connect(self._toggle_sheet)
        self.filters.apply_button.clicked.connect(self.reload)
        self.filters.clear_button.clicked.connect(self._clear)
        self.reload()

    def _clear(self) -> None:
        self.filters.search.clear()
        self.scope.setCurrentIndex(0)
        self.filters.license_type.setCurrentIndex(0)
        self.filters.status.setCurrentIndex(0)
        self._page = 1
        self.reload()

    def reload(self) -> None:
        try:
            with _session() as session:
                rows = list(session.scalars(
                    select(DriverModel).where(DriverModel.is_deleted.is_(False)).order_by(DriverModel.driver_code)
                ))
                self._labels = _equipment_labels(session)
                self._plates, self._links = _fleet_links(session)
        except Exception as exc:
            QMessageBox.critical(self, "رانندگان", str(exc))
            return
        query = self.filters.search.text().strip()
        license_type = self.filters.license_type.currentText()
        status = self.filters.status.currentText()
        if query:
            scope = self.scope.currentText()
            rows = [r for r in rows if query in self._scope_text(r, scope)]
        if license_type != "نوع گواهینامه":
            rows = [r for r in rows if r.license_type == license_type]
        if status != "وضعیت":
            rows = [r for r in rows if r.status == status]
        self._all = rows
        self._render()

    def _render(self) -> None:
        size = self.page.page_size_value()
        pages = max(1, (len(self._all) + size - 1) // size)
        self._page = min(self._page, pages)
        start = (self._page - 1) * size
        chunk = self._all[start:start + size]
        headers = _PAGE_ONE if self._sheet == 0 else _PAGE_TWO
        self.page._headers = headers
        self.page.table.setHorizontalHeaderLabels([*headers, "عملیات"])
        values = []
        for offset, row in enumerate(chunk, start + 1):
            code = row.equipment_code or ""
            permits = "، ".join(name for name, flag in (
                ("هوشمند", row.permit_smart), ("ADR", row.permit_adr),
                ("CPC", row.permit_cpc), ("IDP", row.permit_idp),
            ) if flag)
            if self._sheet == 0:
                values.append([
                    str(offset), row.driver_code, row.full_name, row.national_id or "",
                    row.passport_no or "", row.passport_expires_on or "",
                    self._labels.get(code, code), self._plates.get(str(row.id), ""),
                    row.mobile or "", row.residence or "", row.status, row.hired_on or "",
                    row.coverage or "", row.coverage_company or "",
                ])
            else:
                values.append([
                    str(offset), row.full_name, row.intl_license_number or "",
                    row.intl_license_expires_on or "", row.license_number or "",
                    row.license_type or "", row.license_expires_on or "",
                    "بله" if row.is_owner else "", "بله" if row.is_vehicle_driver else "",
                    permits, row.permit_note or "", row.attachment_title or "",
                    row.status, row.notes or "",
                ])
        self.page.fill(values, status_column=10 if self._sheet == 0 else 12)
        shown_from = start + 1 if chunk else 0
        self.page.set_page(self._page, pages, shown_from, start + len(chunk), len(self._all))

    def _row(self, index: int) -> DriverModel | None:
        absolute = (self._page - 1) * self.page.page_size_value() + index
        if 0 <= absolute < len(self._all):
            return self._all[absolute]
        return None

    def _payload(self, row: DriverModel) -> dict:
        links = self._links.get(str(row.id), ([], ""))
        return {
            "id": str(row.id), "driver_code": row.driver_code, "full_name": row.full_name,
            "national_id": row.national_id or "", "passport_no": row.passport_no or "",
            "passport_expires_on": row.passport_expires_on or "",
            "equipment_code": row.equipment_code or "",
            "vehicle_ids": links[0], "vehicle_labels": {},
            "primary_vehicle_id": links[1],
            "intl_license_number": row.intl_license_number or "",
            "intl_license_expires_on": row.intl_license_expires_on or "",
            "license_number": row.license_number or "",
            "license_type": row.license_type or "", "license_expires_on": row.license_expires_on or "",
            "coverage": row.coverage or "تحت پوشش",
            "coverage_company": row.coverage_company or "",
            "is_owner": row.is_owner, "is_vehicle_driver": row.is_vehicle_driver,
            "permit_smart": row.permit_smart, "permit_adr": row.permit_adr,
            "permit_cpc": row.permit_cpc, "permit_idp": row.permit_idp,
            "permit_note": row.permit_note or "",
            "mobile": row.mobile or "", "residence": row.residence or "",
            "status": row.status, "hired_on": row.hired_on or "",
            "attachment_title": row.attachment_title or "",
            "attachment_path": row.attachment_path or "",
            "photo_path": row.photo_path or "",
            "notes": row.notes or "",
        }

    def _open(self, record: dict | None = None) -> None:
        dialog = DriverRegistrationDialog(self, record)
        dialog.driver_submitted.connect(self._save)
        dialog.exec()

    def _scope_text(self, row: DriverModel, scope: str) -> str:
        plate = self._plates.get(str(row.id), "")
        fields = {
            "شماره کد راننده": row.driver_code,
            "نام و نام خانوادگی": row.full_name,
            "کد ملی": row.national_id,
            "شماره تلفن": row.mobile,
            "شماره پاسپورت": row.passport_no,
            "شماره ناوگان متصل": plate,
        }
        if scope in fields:
            return fields[scope] or ""
        return " ".join(filter(None, [
            row.full_name, row.national_id, row.passport_no, row.license_number,
            row.driver_code, row.mobile, row.equipment_code, plate,
        ]))

    def _paint_portrait(self) -> None:
        row = self._row(self.page.selected_row())
        path = row.photo_path if row is not None else ""
        pixmap = QPixmap(path or "")
        if pixmap.isNull():
            self.portrait.setPixmap(QPixmap())
            self.portrait.setText("تصویر راننده")
            return
        self.portrait.setText("")
        self.portrait.setPixmap(pixmap.scaled(
            self.portrait.size(), Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))

    def _view(self) -> None:
        self._view_row(self.page.selected_row())

    def _view_row(self, index: int) -> None:
        row = self._row(index)
        if row is None:
            QMessageBox.information(self, "نمایش", "یک ردیف را انتخاب کنید.")
            return
        self._paint_portrait()
        path = row.photo_path or ""
        pixmap = QPixmap(path)
        if pixmap.isNull():
            self.detail_photo.setPixmap(QPixmap())
            self.detail_photo.setText("بدون تصویر")
        else:
            self.detail_photo.setText("")
            self.detail_photo.setPixmap(pixmap.scaled(
                self.detail_photo.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        links = self._links.get(str(row.id), ([], ""))
        self.detail_text.setText(
            f"کد: {row.driver_code}\nنام: {row.full_name}\nکد ملی: {row.national_id or '—'}\n"
            f"پاسپورت: {row.passport_no or '—'}\nتلفن: {row.mobile or '—'}\n"
            f"ناوگان: {self._plates.get(str(row.id), '—')}\nوضعیت: {row.status}\n"
            f"سکونت: {row.residence or '—'}\nاستخدام: {row.hired_on or '—'}"
        )
        self.detail.setVisible(True)
        _ = links

    def _edit(self, index: int) -> None:
        row = self._row(index)
        if row is not None:
            self._open(self._payload(row))

    def _save(self, payload: dict) -> None:
        try:
            with _session() as session:
                row = session.get(DriverModel, payload["id"]) if payload.get("id") else None
                if row is None:
                    row = DriverModel(
                        driver_code=payload["driver_code"] or self._next_code(session),
                        full_name=payload["full_name"], status=payload["status"],
                    )
                    session.add(row)
                row.driver_code = payload["driver_code"] or row.driver_code
                row.full_name = payload["full_name"]
                row.national_id = payload["national_id"] or None
                row.passport_no = payload.get("passport_no") or None
                row.passport_expires_on = payload.get("passport_expires_on") or None
                row.equipment_code = payload["equipment_code"] or None
                row.intl_license_number = payload.get("intl_license_number") or None
                row.intl_license_expires_on = payload.get("intl_license_expires_on") or None
                row.license_number = payload["license_number"] or None
                row.license_type = payload["license_type"] or None
                row.license_expires_on = payload["license_expires_on"] or None
                row.coverage = payload.get("coverage") or "تحت پوشش"
                row.coverage_company = payload.get("coverage_company") or None
                row.is_owner = bool(payload.get("is_owner"))
                row.is_vehicle_driver = bool(payload.get("is_vehicle_driver"))
                row.permit_smart = bool(payload.get("permit_smart"))
                row.permit_adr = bool(payload.get("permit_adr"))
                row.permit_cpc = bool(payload.get("permit_cpc"))
                row.permit_idp = bool(payload.get("permit_idp"))
                row.permit_note = payload.get("permit_note") or None
                row.mobile = payload["mobile"] or None
                row.residence = payload["residence"] or None
                row.status = payload["status"]
                row.hired_on = payload["hired_on"] or None
                row.attachment_title = payload.get("attachment_title") or None
                row.attachment_path = payload.get("attachment_path") or None
                row.photo_path = payload.get("photo_path") or None
                row.notes = payload.get("notes") or None
                session.flush()
                _save_links(session, row.id, payload.get("vehicle_ids") or [], payload.get("primary_vehicle_id") or "")
                session.commit()
        except Exception as exc:
            QMessageBox.critical(self, "ثبت راننده", str(exc))
            return
        self.reload()

    @staticmethod
    def _next_code(session: Session) -> str:
        count = len(list(session.scalars(select(DriverModel.driver_code))))
        return f"D-{count + 1:03d}"

    def _delete(self, index: int) -> None:
        row = self._row(index)
        if row is None:
            return
        if QMessageBox.question(self, "حذف", "این راننده حذف شود؟") != QMessageBox.StandardButton.Yes:
            return
        try:
            with _session() as session:
                current = session.get(DriverModel, row.id)
                if current is not None:
                    current.is_deleted = True
                    links = session.scalars(
                        select(DriverVehicleLink).where(
                            DriverVehicleLink.driver_id == current.id,
                            DriverVehicleLink.is_deleted.is_(False),
                        )
                    )
                    for link in links:
                        link.is_deleted = True
                    session.commit()
        except Exception as exc:
            QMessageBox.critical(self, "حذف", str(exc))
            return
        self.reload()

    def _toggle_sheet(self) -> None:
        self._sheet = 1 - self._sheet
        self._sheet_button.setText("ستون‌های صفحه قبل" if self._sheet else "ستون‌های صفحه بعد")
        self._render()

    def _move(self, page: int) -> None:
        if page >= 1:
            self._page = page
            self._render()
