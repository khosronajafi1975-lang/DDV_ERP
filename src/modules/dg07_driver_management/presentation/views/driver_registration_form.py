"""دیالوگ ثبت و ویرایش راننده — DG07."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QTextOption
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, QFrame, QHBoxLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QPlainTextEdit, QPushButton,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.infrastructure.database.engine import get_engine
from src.masterdata.logistics.equipment import EquipmentType
from src.presentation.styles.theme import resolve_ui_font, theme
from src.presentation.widgets.date_picker import DateField


def equipment_choices() -> list[tuple[str, str]]:
    """(code, label) از انواع فعال مستردیتا. فهرست خالی یعنی جدول در دسترس نیست."""
    with Session(get_engine()) as session:
        rows = session.scalars(
            select(EquipmentType)
            .where(EquipmentType.is_active.is_(True))
            .order_by(EquipmentType.display_order, EquipmentType.code)
        )
        return [(row.code, f"{row.name_fa} ({row.code})") for row in rows]


def fleet_choices() -> list[tuple[str, str]]:
    """(id, برچسب) از dg06_fleet_vehicles. فهرست خالی یعنی جدول در دسترس نیست."""
    from src.modules.dg06_fleet_management.models import FleetVehicleModel

    with Session(get_engine()) as session:
        rows = session.scalars(
            select(FleetVehicleModel)
            .where(FleetVehicleModel.is_deleted.is_(False))
            .order_by(FleetVehicleModel.plate_number)
        )
        choices: list[tuple[str, str]] = []
        for row in rows:
            plate = row.plate_number or "بدون پلاک"
            brand = row.brand or ""
            label = f"{plate} — {brand}" if brand else plate
            choices.append((str(row.id), label))
        return choices


class FleetDropDown(QWidget):
    """لیست آبشاری ناوگان با سلول جستجو بالای فهرست. multi=چندتایی با تیک."""

    def __init__(self, choices: list[tuple[str, str]], multi: bool, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._choices = list(choices)
        self._multi = multi
        self._checked: set[str] = set()
        self._selected = ""
        palette = theme.palette
        self._button = QPushButton()
        self._button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._button.setStyleSheet(
            f"QPushButton {{ background: {palette.surface}; color: {palette.text_primary}; "
            f"border: 1px solid {palette.border}; padding: 6px; border-radius: 6px; text-align: right; }}"
        )
        self._button.clicked.connect(self._open)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._button)
        self._refresh_caption()

    def set_checked(self, vehicle_ids: list[str]) -> None:
        self._checked = {str(item) for item in vehicle_ids if item}
        self._refresh_caption()

    def set_selected(self, vehicle_id: str) -> None:
        self._selected = str(vehicle_id or "")
        self._refresh_caption()

    def checked_ids(self) -> list[str]:
        order = [vehicle_id for vehicle_id, _label in self._choices if vehicle_id in self._checked]
        return order

    def selected_id(self) -> str:
        return self._selected

    def _label(self, vehicle_id: str) -> str:
        for choice_id, label in self._choices:
            if choice_id == vehicle_id:
                return label
        return ""

    def _refresh_caption(self) -> None:
        if self._multi:
            labels = [self._label(vehicle_id) for vehicle_id in self.checked_ids()]
            self._button.setText(" ، ".join(labels) if labels else "انتخاب کنید")
            return
        self._button.setText(self._label(self._selected) if self._selected else "پیش‌فرض ندارد")

    def _open(self) -> None:
        palette = theme.palette
        popup = QFrame(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        popup.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        popup.setStyleSheet(
            f"QFrame {{ background: {palette.surface}; border: 1px solid {palette.border}; }}"
            f"QLineEdit, QListWidget {{ background: {palette.surface}; color: {palette.text_primary}; "
            f"border: 1px solid {palette.border}; padding: 4px; }}"
        )
        box = QVBoxLayout(popup)
        box.setContentsMargins(6, 6, 6, 6)
        search = QLineEdit()
        search.setPlaceholderText("جستجوی شماره پلاک")
        listing = QListWidget()
        listing.setMinimumHeight(180)

        def fill(text: str) -> None:
            listing.blockSignals(True)
            listing.clear()
            query = text.strip()
            if not self._multi:
                clear_item = QListWidgetItem("پیش‌فرض ندارد")
                clear_item.setData(Qt.ItemDataRole.UserRole, "")
                if not query:
                    listing.addItem(clear_item)
            matched = 0
            for vehicle_id, label in self._choices:
                if query and query not in label:
                    continue
                matched += 1
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, vehicle_id)
                if self._multi:
                    item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                    state = Qt.CheckState.Checked if vehicle_id in self._checked else Qt.CheckState.Unchecked
                    item.setCheckState(state)
                listing.addItem(item)
            if matched == 0:
                empty = QListWidgetItem("ناوگان ثبت‌شده‌ای نیست" if not self._choices else "موردی یافت نشد")
                empty.setFlags(Qt.ItemFlag.NoItemFlags)
                listing.addItem(empty)
            listing.blockSignals(False)

        def on_changed(item: QListWidgetItem) -> None:
            vehicle_id = item.data(Qt.ItemDataRole.UserRole)
            if not vehicle_id:
                return
            if item.checkState() == Qt.CheckState.Checked:
                self._checked.add(str(vehicle_id))
            else:
                self._checked.discard(str(vehicle_id))
            self._refresh_caption()

        def on_clicked(item: QListWidgetItem) -> None:
            if self._multi:
                return
            vehicle_id = item.data(Qt.ItemDataRole.UserRole)
            if vehicle_id is None and item.flags() == Qt.ItemFlag.NoItemFlags:
                return
            self._selected = str(vehicle_id or "")
            self._refresh_caption()
            popup.close()

        search.textChanged.connect(fill)
        if self._multi:
            listing.itemChanged.connect(on_changed)
        else:
            listing.itemClicked.connect(on_clicked)
        fill("")
        box.addWidget(search)
        box.addWidget(listing)
        popup.setFixedWidth(max(self.width(), 280))
        popup.move(self.mapToGlobal(self.rect().bottomLeft()))
        search.setFocus()
        popup.show()


COMPANY_NAME = "دنیا داران والا"
_DRIVER_NAME_FIELDS = ("driver_name", "assigned_driver", "owner_name", "driver_full_name")


def fleet_for_driver(name: str) -> list[tuple[str, str]]:
    """ناوگان‌هایی که نام راننده‌شان با نام فرم یکی است. خالی بودن خطا نیست."""
    from src.modules.dg06_fleet_management.models import FleetVehicleModel

    needle = name.strip()
    if not needle:
        return []
    with Session(get_engine()) as session:
        rows = session.scalars(
            select(FleetVehicleModel).where(FleetVehicleModel.is_deleted.is_(False))
        ).all()
    found: list[tuple[str, str]] = []
    for row in rows:
        names = " ".join(str(getattr(row, field, "") or "") for field in _DRIVER_NAME_FIELDS)
        if needle not in names:
            continue
        plate = row.plate_number or "بدون پلاک"
        brand = getattr(row, "brand", "") or ""
        found.append((str(row.id), f"{plate} — {brand}" if brand else plate))
    return found


class FleetSearch(QWidget):
    """اتصال ناوگان فقط از نتیجهٔ جستجوی نام راننده. خالی ماندن مجاز است."""

    def __init__(self, name_of, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._name_of = name_of
        self._ids: list[str] = []
        self._labels: dict[str, str] = {}
        self.caption = QLineEdit()
        self.caption.setReadOnly(True)
        self.caption.setPlaceholderText("اختیاری — با جستجو انتخاب می‌شود")
        button = QPushButton("جستجو")
        button.clicked.connect(self._search)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.caption, 1)
        row.addWidget(button)

    def set_links(self, vehicle_ids: list[str], labels: dict[str, str]) -> None:
        self._ids = [str(item) for item in vehicle_ids if item]
        self._labels.update(labels)
        self._paint()

    def ids(self) -> list[str]:
        return list(self._ids)

    def _paint(self) -> None:
        self.caption.setText(" ، ".join(self._labels.get(item, item) for item in self._ids))

    def _search(self) -> None:
        try:
            choices = fleet_choices()
        except Exception as exc:
            QMessageBox.warning(self, "ناوگان", str(exc))
            return
        dialog = QDialog(self.window())
        dialog.setWindowTitle("ناوگان متصل")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dialog.setMinimumWidth(360)
        layout = QVBoxLayout(dialog)
        search = QLineEdit()
        search.setPlaceholderText("جستجوی شماره پلاک")
        layout.addWidget(search)
        listing = QListWidget()
        listing.setMinimumHeight(220)

        def fill(text: str) -> None:
            listing.blockSignals(True)
            listing.clear()
            query = text.strip()
            for vehicle_id, label in choices:
                if query and query not in label:
                    continue
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, vehicle_id)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(
                    Qt.CheckState.Checked if vehicle_id in self._ids else Qt.CheckState.Unchecked
                )
                listing.addItem(item)
            if listing.count() == 0:
                empty = QListWidgetItem("ناوگان ثبت‌شده‌ای نیست" if not choices else "موردی یافت نشد")
                empty.setFlags(Qt.ItemFlag.NoItemFlags)
                listing.addItem(empty)
            listing.blockSignals(False)

        def remember(item: QListWidgetItem) -> None:
            vehicle_id = item.data(Qt.ItemDataRole.UserRole)
            if not vehicle_id:
                return
            vehicle_id = str(vehicle_id)
            if item.checkState() == Qt.CheckState.Checked:
                if vehicle_id not in self._ids:
                    self._ids.append(vehicle_id)
            elif vehicle_id in self._ids:
                self._ids.remove(vehicle_id)

        search.textChanged.connect(fill)
        listing.itemChanged.connect(remember)
        fill("")
        layout.addWidget(listing)
        accept = QPushButton("تأیید")
        accept.clicked.connect(dialog.accept)
        layout.addWidget(accept)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self._labels = {vehicle_id: label for vehicle_id, label in choices}
        self._paint()


class DriverRegistrationDialog(QDialog):
    driver_submitted = Signal(dict)

    def __init__(self, parent: QWidget | None = None, record: dict | None = None) -> None:
        super().__init__(parent)
        self._record_id = (record or {}).get("id")
        self.setWindowTitle("ویرایش راننده" if self._record_id else "ثبت راننده جدید")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setMinimumWidth(480)
        self.resize(516, 720)
        self.setFont(resolve_ui_font(theme.typography.body))
        palette = theme.palette
        self.setStyleSheet(
            f"QDialog {{ background: {palette.surface}; color: {palette.text_primary}; }}"
            f"QLineEdit, QComboBox, QListWidget, QCheckBox {{ background: {palette.surface}; color: {palette.text_primary}; "
            f"border: 1px solid {palette.border}; padding: 6px; border-radius: 6px; }}"
            "QCheckBox { border: none; padding: 2px; }"
            "QPlainTextEdit { background: #ffffff; color: #0f172a; "
            "border: 1px solid #cbd5e1; padding: 6px; border-radius: 6px; }"
        )
        root_layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        host = QWidget()
        host.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        form_layout = QFormLayout(host)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignTop)
        form_layout.setContentsMargins(12, 8, 12, 8)
        self.driver_code = QLineEdit(); self.driver_code.setPlaceholderText("مثال: D-001 — بعداً از تنظیمات")
        self.full_name = QLineEdit()
        self.national_id = QLineEdit(); self.national_id.setMaxLength(10)
        self.passport_no = QLineEdit(); self.passport_no.setMaxLength(20)
        self.passport_expires_on = DateField()
        self.active_visas = QPlainTextEdit()
        self.active_visas.setPlaceholderText("نام کشور هر ویزا را دستی بنویسید؛ چند ویزا را با ویرگول یا خط جدید جدا کنید")
        self.active_visas.setFixedHeight(72)
        self.active_visas.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.active_visas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        visa_option = QTextOption()
        visa_option.setTextDirection(Qt.LayoutDirection.RightToLeft)
        visa_option.setAlignment(Qt.AlignmentFlag.AlignRight)
        visa_option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.active_visas.document().setDefaultTextOption(visa_option)
        self.active_visas.setStyleSheet(
            "QPlainTextEdit { background:#ffffff; color:#0f172a; border:1px solid #cbd5e1; "
            "border-radius:6px; padding:6px; }"
        )
        self.equipment_code = QComboBox()
        self.equipment_code.addItem("انتخاب کنید", "")
        try:
            choices = equipment_choices()
        except Exception as exc:
            choices = []
            self.equipment_code.setToolTip(str(exc))
        if not choices:
            self.equipment_code.addItem("نوع تجهیزاتی در مستردیتا نیست", "")
        for code, label in choices:
            self.equipment_code.addItem(label, code)
        self.fleet = FleetSearch(lambda: self.full_name.text())
        self.intl_license_number = QLineEdit()
        self.intl_license_expires_on = DateField()
        self.license_number = QLineEdit()
        self.license_type = QComboBox(); self.license_type.addItems(["", "سنگین", "سبک"])
        self.license_expires_on = DateField()
        self.coverage = QComboBox(); self.coverage.addItems(["تحت پوشش", "خارج از پوشش"])
        self.coverage.currentTextChanged.connect(self._apply_coverage)
        self.coverage_company = QLineEdit()
        role = QHBoxLayout()
        self.is_owner = QCheckBox("مالک خودرو")
        self.is_vehicle_driver = QCheckBox("راننده خودرو")
        role.addWidget(self.is_owner)
        role.addWidget(self.is_vehicle_driver)
        role_host = QWidget(); role_host.setLayout(role)
        permits = QHBoxLayout()
        self.permit_smart = QCheckBox("کارت هوشمند")
        self.permit_adr = QCheckBox("کارت ADR")
        self.permit_cpc = QCheckBox("کارت CPC")
        self.permit_idp = QCheckBox("کارت IDP")
        for box in (self.permit_smart, self.permit_adr, self.permit_cpc, self.permit_idp):
            permits.addWidget(box)
        permit_host = QWidget(); permit_host.setLayout(permits)
        self.permit_note = QLineEdit(); self.permit_note.setPlaceholderText("مجوز موردی")
        self.mobile = QLineEdit()
        self.residence = QPlainTextEdit()
        self.residence.setPlaceholderText("آدرس محل سکونت؛ متن طولانی به خط بعد می‌رود")
        self.residence.setFixedHeight(72)
        self.residence.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.residence.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        residence_option = QTextOption()
        residence_option.setTextDirection(Qt.LayoutDirection.RightToLeft)
        residence_option.setAlignment(Qt.AlignmentFlag.AlignRight)
        residence_option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.residence.document().setDefaultTextOption(residence_option)
        self.status = QComboBox(); self.status.addItems(["فعال", "در حال بررسی", "غیرفعال"])
        self.hired_on = DateField()
        self.attachment_title = QLineEdit(); self.attachment_title.setPlaceholderText("مثلاً عکس پاسپورت")
        self._attachment_source = ""
        self.attachment_name = QLineEdit(); self.attachment_name.setReadOnly(True)
        pick = QPushButton("انتخاب فایل")
        pick.clicked.connect(self._pick_file)
        file_row = QHBoxLayout()
        file_row.addWidget(self.attachment_name, 1)
        file_row.addWidget(pick)
        file_host = QWidget(); file_host.setLayout(file_row)
        self.notes = QLineEdit()
        self._photo_source = ""
        self.photo_name = QLineEdit(); self.photo_name.setReadOnly(True)
        self.photo_preview = QLabel("بدون تصویر")
        self.photo_preview.setFixedSize(96, 120)
        self.photo_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_preview.setStyleSheet("border:1px solid #cbd5e1; border-radius:8px; background:#f8fafc;")
        photo_pick = QPushButton("افزودن تصویر")
        photo_pick.clicked.connect(self._pick_photo)
        photo_row = QHBoxLayout()
        photo_row.addWidget(self.photo_preview)
        photo_col = QVBoxLayout()
        photo_col.addWidget(self.photo_name)
        photo_col.addWidget(photo_pick)
        photo_row.addLayout(photo_col, 1)
        photo_host = QWidget(); photo_host.setLayout(photo_row)
        for label, widget in (
            ("کد راننده", self.driver_code), ("نام و نام خانوادگی *", self.full_name),
            ("کد ملی", self.national_id), ("شماره پاسپورت", self.passport_no),
            ("انقضای پاسپورت", self.passport_expires_on), ("ویزاهای فعال", self.active_visas),
            ("نوع تجهیزات", self.equipment_code),
            ("اتصال به ناوگان", self.fleet), ("شماره گواهینامه بین‌المللی", self.intl_license_number),
            ("انقضای گواهینامه بین‌المللی", self.intl_license_expires_on),
            ("شماره گواهینامه داخلی", self.license_number), ("نوع گواهینامه داخلی", self.license_type),
            ("انقضای گواهینامه داخلی", self.license_expires_on), ("پوشش راننده", self.coverage),
            ("شرکت پوشش‌دهنده", self.coverage_company), ("مالک / راننده", role_host),
            ("مجوزها", permit_host), ("مجوز موردی", self.permit_note),
            ("موبایل", self.mobile), ("محل سکونت", self.residence),
            ("وضعیت", self.status), ("تاریخ استخدام", self.hired_on),
            ("نام پیوست", self.attachment_title), ("فایل پیوست", file_host),
            ("تصویر راننده", photo_host),
            ("توضیحات تکمیلی", self.notes),
        ):
            if isinstance(widget, (QLineEdit, QComboBox, QPlainTextEdit, DateField)):
                widget.setMinimumWidth(0)
                widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            form_layout.addRow(label, widget)
        record = record or {}
        self.driver_code.setText(record.get("driver_code") or "")
        self.full_name.setText(record.get("full_name") or "")
        self.national_id.setText(record.get("national_id") or "")
        self.passport_no.setText(record.get("passport_no") or "")
        self.passport_expires_on.setText(record.get("passport_expires_on") or "")
        self.active_visas.setPlainText(record.get("active_visas") or "")
        saved = record.get("equipment_code") or ""
        index = self.equipment_code.findData(saved)
        self.equipment_code.setCurrentIndex(index if index >= 0 else 0)
        self.fleet.set_links(record.get("vehicle_ids") or [], record.get("vehicle_labels") or {})
        self.intl_license_number.setText(record.get("intl_license_number") or "")
        self.intl_license_expires_on.setText(record.get("intl_license_expires_on") or "")
        self.license_number.setText(record.get("license_number") or "")
        self.license_type.setCurrentText(record.get("license_type") or "")
        self.license_expires_on.setText(record.get("license_expires_on") or "")
        self.coverage.setCurrentText(record.get("coverage") or "تحت پوشش")
        self.coverage_company.setText(record.get("coverage_company") or "")
        self._apply_coverage(self.coverage.currentText())
        self.is_owner.setChecked(bool(record.get("is_owner")))
        self.is_vehicle_driver.setChecked(bool(record.get("is_vehicle_driver")))
        self.permit_smart.setChecked(bool(record.get("permit_smart")))
        self.permit_adr.setChecked(bool(record.get("permit_adr")))
        self.permit_cpc.setChecked(bool(record.get("permit_cpc")))
        self.permit_idp.setChecked(bool(record.get("permit_idp")))
        self.permit_note.setText(record.get("permit_note") or "")
        self.mobile.setText(record.get("mobile") or "")
        self.residence.setPlainText(record.get("residence") or "")
        self.status.setCurrentText(record.get("status") or "فعال")
        self.hired_on.setText(record.get("hired_on") or "")
        self.attachment_title.setText(record.get("attachment_title") or "")
        self.attachment_name.setText(record.get("attachment_path") or "")
        self.photo_name.setText(record.get("photo_path") or "")
        self._show_photo(record.get("photo_path") or "")
        self.notes.setText(record.get("notes") or "")
        scroll.setWidget(host)
        root_layout.addWidget(scroll, 1)
        actions = QHBoxLayout()
        cancel = QPushButton("انصراف")
        save = QPushButton("ذخیره")
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self._submit)
        actions.addWidget(cancel)
        actions.addWidget(save)
        root_layout.addLayout(actions)

    def _apply_coverage(self, text: str) -> None:
        covered = text == "تحت پوشش"
        self.coverage_company.setReadOnly(covered)
        if covered:
            self.coverage_company.setText(COMPANY_NAME)

    def _pick_file(self) -> None:
        path, _filter = QFileDialog.getOpenFileName(self, "پیوست راننده")
        if path:
            self._attachment_source = path
            self.attachment_name.setText(path)

    def _pick_photo(self) -> None:
        path, _filter = QFileDialog.getOpenFileName(
            self, "تصویر راننده", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if path:
            self._photo_source = path
            self.photo_name.setText(path)
            self._show_photo(path)

    def _show_photo(self, path: str) -> None:
        pixmap = QPixmap(path) if path else QPixmap()
        if pixmap.isNull():
            self.photo_preview.setPixmap(QPixmap())
            self.photo_preview.setText("بدون تصویر")
            return
        self.photo_preview.setText("")
        self.photo_preview.setPixmap(pixmap.scaled(
            self.photo_preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))

    def _store_photo(self) -> str:
        source = self._photo_source
        if not source:
            return self.photo_name.text().strip()
        from pathlib import Path
        import shutil

        code = self.driver_code.text().strip() or self.full_name.text().strip() or "driver"
        safe = "".join(ch if ch.isalnum() else "_" for ch in code)[:40]
        folder = Path.home() / "DDV_ERP" / "drivers" / safe
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"photo{Path(source).suffix.lower()}"
        if Path(source).resolve() != target.resolve():
            shutil.copy2(source, target)
        return str(target)

    def _store_attachment(self) -> str:
        source = self._attachment_source
        if not source:
            return self.attachment_name.text().strip()
        from pathlib import Path
        import shutil

        code = self.driver_code.text().strip() or self.full_name.text().strip() or "driver"
        safe = "".join(ch if ch.isalnum() else "_" for ch in code)[:40]
        title = self.attachment_title.text().strip() or Path(source).stem
        safe_title = "".join(ch if ch.isalnum() else "_" for ch in title)[:40]
        folder = Path.home() / "DDV_ERP" / "drivers" / safe
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{safe_title}{Path(source).suffix}"
        if Path(source).resolve() != target.resolve():
            shutil.copy2(source, target)
        return str(target)

    def _submit(self) -> None:
        name = self.full_name.text().strip()
        national_id = self.national_id.text().strip()
        if not name:
            QMessageBox.warning(self, "ثبت راننده", "نام راننده الزامی است.")
            return
        if national_id and (len(national_id) != 10 or not national_id.isdigit()):
            QMessageBox.warning(self, "ثبت راننده", "کد ملی باید ۱۰ رقم باشد.")
            return
        vehicle_ids = self.fleet.ids()
        primary = vehicle_ids[0] if vehicle_ids else ""
        try:
            attachment = self._store_attachment()
            photo = self._store_photo()
        except Exception as exc:
            QMessageBox.warning(self, "پیوست", str(exc))
            return
        self.driver_submitted.emit({
            "id": self._record_id,
            "driver_code": self.driver_code.text().strip(),
            "full_name": name,
            "national_id": national_id,
            "passport_no": self.passport_no.text().strip(),
            "passport_expires_on": self.passport_expires_on.text().strip(),
            "active_visas": self.active_visas.toPlainText().strip(),
            "equipment_code": self.equipment_code.currentData() or "",
            "vehicle_ids": vehicle_ids,
            "primary_vehicle_id": primary,
            "intl_license_number": self.intl_license_number.text().strip(),
            "intl_license_expires_on": self.intl_license_expires_on.text().strip(),
            "license_number": self.license_number.text().strip(),
            "license_type": self.license_type.currentText(),
            "license_expires_on": self.license_expires_on.text().strip(),
            "coverage": self.coverage.currentText(),
            "coverage_company": self.coverage_company.text().strip(),
            "is_owner": self.is_owner.isChecked(),
            "is_vehicle_driver": self.is_vehicle_driver.isChecked(),
            "permit_smart": self.permit_smart.isChecked(),
            "permit_adr": self.permit_adr.isChecked(),
            "permit_cpc": self.permit_cpc.isChecked(),
            "permit_idp": self.permit_idp.isChecked(),
            "permit_note": self.permit_note.text().strip(),
            "mobile": self.mobile.text().strip(),
            "residence": self.residence.toPlainText().strip(),
            "status": self.status.currentText(),
            "hired_on": self.hired_on.text().strip(),
            "attachment_title": self.attachment_title.text().strip(),
            "attachment_path": attachment,
            "photo_path": photo,
            "notes": self.notes.text().strip(),
        })
        self.accept()

