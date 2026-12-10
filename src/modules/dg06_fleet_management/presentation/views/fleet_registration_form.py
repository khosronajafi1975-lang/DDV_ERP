"""دیالوگ ثبت و ویرایش وسیله — DG06.

چیدمان برای بازبینی است. ستون‌های فعلی (پلاک، VIN، وزن، ابعاد، وضعیت)
همان مسیر قبلی را دارند. بقیه داخل extra می‌ماند تا ستون‌ها تأیید شود.
"""

from __future__ import annotations

import re

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy.orm import Session

from src.infrastructure.database.engine import get_engine
from src.masterdata.logistics.equipment import EquipmentType
from src.presentation.styles.theme import resolve_ui_font, theme
from src.presentation.widgets.date_picker import DateField

_STATUSES = (
    ("AVAILABLE", "آماده"),
    ("IN_TRANSIT", "در مسیر"),
    ("MAINTENANCE", "تعمیر"),
    ("INACTIVE", "غیرفعال"),
)
_PLATE_KINDS = ("", "ملی", "ترانزیت", "موقت", "گذر موقت")
_PLATE_LETTERS = (
    "الف", "ب", "پ", "ت", "ج", "د", "س", "ص", "ط", "ع", "ق", "ل", "م", "ن", "و", "ه", "ی",
)
_TO_LATIN = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
_TO_PERSIAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_PLATE_LETTER_RE = "|".join(sorted(_PLATE_LETTERS, key=len, reverse=True))
_PLATE_RE = re.compile(rf"^(\d{{2}})({_PLATE_LETTER_RE})(\d{{3}})-ایران(\d{{2}})$")
_OWNERSHIP_STATUS = ("", "فعال", "متوقف", "در انتقال")
_OWNERSHIP_KIND = ("", "ملکی", "استیجاری", "مشارکتی")
_TECH = ("", "سالم", "نیاز به تعمیر", "متوقف")
_PHOTO = ("", "ندارد", "دارد", "ناقص")
_TANK_TYPES = (
    "",
    "ایزو تانک T11",
    "ایزو تانک T14",
    "LPG تانک",
    "فلش تانک",
    "تانکر چهار ماده",
)


def equipment_choices() -> list[tuple[str, str]]:
    """فقط انواع فعال. اگر جدول در دسترس نباشد لیست خالی برمی‌گردد."""
    try:
        with Session(get_engine()) as session:
            rows = (
                session.query(EquipmentType)
                .filter(EquipmentType.is_active.is_(True))
                .order_by(EquipmentType.display_order, EquipmentType.code)
                .all()
            )
            return [(str(row.id), f"{row.name_fa} ({row.code})") for row in rows]
    except Exception:
        return []


def _optional_int(text: str, label: str) -> int | None:
    raw = (text or "").strip()
    if not raw:
        return None
    if not raw.isdigit():
        raise ValueError(f"{label} باید عدد صحیح باشد.")
    return int(raw)


def _is_tank(label: str) -> bool:
    folded = (label or "").casefold()
    return any(key in folded for key in ("تانک", "مخزن", "tank", "t11", "t14", "lpg"))


def _box(title: str) -> tuple[QGroupBox, QFormLayout]:
    box = QGroupBox(title)
    form = QFormLayout(box)
    form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
    form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    form.setFormAlignment(Qt.AlignmentFlag.AlignTop)
    form.setContentsMargins(10, 16, 10, 8)
    form.setVerticalSpacing(6)
    return box, form


def _latin_digits(text: str) -> str:
    return (text or "").translate(_TO_LATIN).strip()


def _persian_digits(text: str) -> str:
    return (text or "").translate(_TO_PERSIAN)


def parse_national_plate(stored: str) -> tuple[str, str]:
    """رشتهٔ ذخیره‌شده را به (#####-##, حرف) برمی‌گرداند. نامعتبر باشد خام برمی‌گردد."""
    raw = _latin_digits(stored).replace(" ", "")
    match = _PLATE_RE.match(raw)
    if not match:
        return raw, ""
    series, letter, number, province = match.groups()
    return f"{series}{number}-{province}", letter


def compose_national_plate(digits_text: str, letter: str) -> str:
    """11334-11 و حرف ب را به 11ب334-ایران11 تبدیل می‌کند."""
    raw = _latin_digits(digits_text).replace(" ", "")
    letter = (letter or "").strip()
    if not raw and not letter:
        raise ValueError("پلاک داخلی الزامی است.")
    if "-" not in raw or letter not in _PLATE_LETTERS:
        raise ValueError("پلاک ملی ناقص است. نمونه: 11334-11 و حرف ب.")
    left, province = raw.split("-", 1)
    if not (left.isdigit() and len(left) == 5 and province.isdigit() and len(province) == 2):
        raise ValueError("پلاک ملی باید پنج رقم، خط تیره، و کد استان دو رقمی باشد.")
    return f"{left[:2]}{letter}{left[2:]}-ایران{province}"


def _line(placeholder: str = "", limit: int = 0) -> QLineEdit:
    widget = QLineEdit()
    widget.setAlignment(Qt.AlignmentFlag.AlignRight)
    widget.setMinimumHeight(30)
    if placeholder:
        widget.setPlaceholderText(placeholder)
    if limit:
        widget.setMaxLength(limit)
    return widget


class IranPlatePreview(QWidget):
    """پیش‌نمایش پلاک ملی. چیدمان خود ویجت چپ‌به‌راست است، مثل پلاک واقعی."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._series = ""
        self._letter = ""
        self._number = ""
        self._province = ""
        self.setMinimumHeight(78)
        self.setMaximumHeight(96)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

    def set_parts(self, series: str, letter: str, number: str, province: str) -> None:
        self._series = series
        self._letter = letter
        self._number = number
        self._province = province
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bounds = self.rect().adjusted(4, 6, -4, -8)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 40))
        painter.drawRoundedRect(bounds.adjusted(2, 3, 2, 3), 8, 8)
        painter.setPen(QPen(QColor("#1a1a1a"), 2))
        painter.setBrush(QColor("#f3f4f6"))
        painter.drawRoundedRect(bounds, 8, 8)

        blue_width = max(46, int(bounds.width() * 0.16))
        province_width = max(58, int(bounds.width() * 0.22))
        blue = bounds.adjusted(1, 1, -bounds.width() + blue_width, -1)
        province = bounds.adjusted(bounds.width() - province_width, 1, -1, -1)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#003399"))
        painter.drawRoundedRect(blue, 6, 6)
        painter.drawRect(blue.adjusted(blue.width() // 2, 0, 0, 0))

        flag = blue.adjusted(8, 10, -8, -blue.height() + 28)
        stripe = max(3, flag.height() // 3)
        painter.setBrush(QColor("#239f40"))
        painter.drawRect(flag.left(), flag.top(), flag.width(), stripe)
        painter.setBrush(QColor("#ffffff"))
        painter.drawRect(flag.left(), flag.top() + stripe, flag.width(), stripe)
        painter.setBrush(QColor("#da0000"))
        painter.drawRect(flag.left(), flag.top() + 2 * stripe, flag.width(), flag.height() - 2 * stripe)

        painter.setPen(QColor("#ffffff"))
        small = QFont(self.font())
        small.setBold(True)
        small.setPixelSize(max(9, bounds.height() // 9))
        painter.setFont(small)
        painter.drawText(blue.adjusted(0, 28, 0, -2), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, "IR")
        painter.drawText(blue.adjusted(0, 40, 0, -2), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, "IRAN")

        painter.setPen(QPen(QColor("#222222"), 2))
        split = province.left()
        painter.drawLine(split, bounds.top() + 6, split, bounds.bottom() - 6)

        series = _persian_digits(self._series or "۰۰")
        letter = self._letter or "ب"
        number = _persian_digits(self._number or "۰۰۰")
        province_no = _persian_digits(self._province or "۰۰")
        faded = not (self._series and self._letter and self._number and self._province)
        painter.setPen(QColor("#9aa0a6") if faded else QColor("#111111"))
        main = QFont(self.font())
        main.setBold(True)
        main.setPixelSize(max(26, int(bounds.height() * 0.52)))
        painter.setFont(main)
        main_rect = bounds.adjusted(blue_width + 4, 0, -province_width - 4, 0)
        painter.drawText(main_rect, Qt.AlignmentFlag.AlignCenter, f"{series} {letter} {number}")

        caption = QFont(self.font())
        caption.setBold(True)
        caption.setPixelSize(max(11, bounds.height() // 6))
        painter.setFont(caption)
        painter.setPen(QColor("#9aa0a6") if faded else QColor("#111111"))
        painter.drawText(province.adjusted(0, 4, 0, -province.height() // 2), Qt.AlignmentFlag.AlignCenter, "ایران")
        big = QFont(main)
        big.setPixelSize(max(20, int(bounds.height() * 0.40)))
        painter.setFont(big)
        painter.drawText(province.adjusted(0, province.height() // 2 - 2, 0, -2), Qt.AlignmentFlag.AlignCenter, province_no)
        painter.end()


class FleetRegistrationDialog(QDialog):
    """فرم ورود ناوگان. vehicle_submitted دیکشنری فیلدها را می‌فرستد."""

    vehicle_submitted = Signal(dict)

    def __init__(self, parent: QWidget | None = None, record: dict | None = None) -> None:
        super().__init__(parent)
        self._record_id = None if record is None else record.get("id")
        self.setWindowTitle("ویرایش وسیله" if record else "ثبت وسیله جدید")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setMinimumSize(440, 480)
        self.resize(480, 640)
        self.setFont(resolve_ui_font(theme.typography.body))
        palette = theme.palette
        self.setStyleSheet(
            f"QDialog {{ background:{palette.surface}; color:{palette.text_primary}; }}"
            f"QGroupBox {{ font-weight:600; border:1px solid {palette.border}; "
            "border-radius:8px; margin-top:12px; padding-top:8px; }}"
            "QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; "
            "padding: 0 8px; }"
            f"QLineEdit, QComboBox, QPlainTextEdit {{ background:{palette.surface}; "
            f"color:{palette.text_primary}; border:1px solid {palette.border}; "
            "border-radius:6px; padding:4px 8px; min-height:28px; }}"
            "QScrollArea { border: none; }"
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        host = QVBoxLayout(body)
        host.setSpacing(8)
        host.setContentsMargins(2, 2, 2, 2)

        identity, identity_form = _box("شناسنامه")
        self._code = _line("کد داخلی وسیله")
        self._equipment = QComboBox()
        self._equipment.addItem("—", "")
        for value, label in equipment_choices():
            self._equipment.addItem(label, value)
        self._equipment.currentIndexChanged.connect(self._sync_tank)
        self._plate_digits = _line("11334-11", 8)
        self._plate_letter = QComboBox()
        self._plate_letter.addItem("حرف")
        self._plate_letter.addItems(list(_PLATE_LETTERS))
        self._plate_view = IranPlatePreview()
        self._plate_digits.textChanged.connect(self._refresh_plate)
        self._plate_letter.currentIndexChanged.connect(self._refresh_plate)
        plate_host = QWidget()
        plate_layout = QVBoxLayout(plate_host)
        plate_layout.setContentsMargins(0, 0, 0, 0)
        plate_layout.setSpacing(6)
        plate_row = QWidget()
        plate_row_layout = QVBoxLayout(plate_row)
        plate_row_layout.setContentsMargins(0, 0, 0, 0)
        plate_row_layout.setSpacing(4)
        plate_row_layout.addWidget(self._plate_digits)
        plate_row_layout.addWidget(self._plate_letter)
        plate_layout.addWidget(plate_row)
        plate_layout.addWidget(self._plate_view)
        self._plate_kind = QComboBox()
        self._plate_kind.addItems(list(_PLATE_KINDS))
        self._transit_tractor = _line()
        self._transit_trailer = _line()
        self._vehicle_kind = _line()
        self._brand = _line()
        self._model = _line()
        self._year = _line("سال ساخت")
        self._vin = _line("۱۷ نویسه، اختیاری", 17)
        self._engine = _line()
        for label, widget in (
            ("کد وسیله نقلیه", self._code),
            ("نوع وسیله (تجهیزات)", self._equipment),
            ("شماره پلاک ملی", plate_host),
            ("نوع پلاک", self._plate_kind),
            ("پلاک ترانزیت کشنده", self._transit_tractor),
            ("پلاک ترانزیت تریلر", self._transit_trailer),
            ("نوع خودرو", self._vehicle_kind),
            ("برند خودرو", self._brand),
            ("مدل خودرو", self._model),
            ("سال ساخت", self._year),
            ("شماره شاسی", self._vin),
            ("شماره موتور", self._engine),
        ):
            identity_form.addRow(label, widget)
        host.addWidget(identity)

        measure, measure_form = _box("ظرفیت و تریلر")
        self._capacity = _line()
        self._volume = _line()
        self._tare = _line()
        self._gross = _line()
        self._axles = _line()
        self._trailer_maker = _line()
        self._trailer_type = _line()
        self._trailer_size = _line("طول × عرض × ارتفاع")
        for label, widget in (
            ("ظرفیت وزنی", self._capacity),
            ("ظرفیت حجمی", self._volume),
            ("وزن خالی با تریلر (کیلوگرم)", self._tare),
            ("وزن ناخالص مجاز (کیلوگرم)", self._gross),
            ("تعداد محور", self._axles),
            ("سازنده تریلر", self._trailer_maker),
            ("نوع تریلر", self._trailer_type),
            ("مشخصات ابعادی تریلر", self._trailer_size),
        ):
            measure_form.addRow(label, widget)
        host.addWidget(measure)

        owner, owner_form = _box("مالکیت و راننده")
        self._own_status = QComboBox()
        self._own_status.addItems(list(_OWNERSHIP_STATUS))
        self._own_kind = QComboBox()
        self._own_kind.addItems(list(_OWNERSHIP_KIND))
        self._owner_name = _line()
        self._owner_code = _line()
        self._driver_name = _line()
        self._driver_code = _line()
        for label, widget in (
            ("وضعیت مالکیت", self._own_status),
            ("نوع مالکیت", self._own_kind),
            ("نام مالک", self._owner_name),
            ("کد مالک", self._owner_code),
            ("راننده متصل", self._driver_name),
            ("کد راننده", self._driver_code),
        ):
            owner_form.addRow(label, widget)
        host.addWidget(owner)

        docs, docs_form = _box("مدارک و بیمه")
        self._third_party = DateField()
        self._liability = DateField()
        self._body_until = DateField()
        self._inspection = DateField()
        self._tech = QComboBox()
        self._tech.addItems(list(_TECH))
        self._repairs = QPlainTextEdit()
        self._repairs.setFixedHeight(64)
        self._repairs.setPlaceholderText("سوابق تعمیر در حد پایه")
        self._carnets = _line("شماره کاپوتاژ")
        self._title_until = DateField()
        self._health_until = DateField()
        self._smart_until = DateField()
        self._cemt_until = DateField()
        self._photo = QComboBox()
        self._photo.addItems(list(_PHOTO))
        for label, widget in (
            ("انقضای بیمه شخص ثالث", self._third_party),
            ("اعتبار بیمه مسئولیت مدنی", self._liability),
            ("اعتبار بیمه بدنه", self._body_until),
            ("انقضای معاینه فنی", self._inspection),
            ("وضعیت فنی", self._tech),
            ("سوابق تعمیرات", self._repairs),
            ("شماره کاپوتاژ گمرکی", self._carnets),
            ("انقضای دفترچه مالکیت", self._title_until),
            ("انقضای دفترچه سلامت", self._health_until),
            ("انقضای کارت هوشمند", self._smart_until),
            ("اعتبار مجوز CEMT", self._cemt_until),
            ("وضعیت فتوگرافی", self._photo),
        ):
            docs_form.addRow(label, widget)
        host.addWidget(docs)

        track, track_form = _box("ردیاب و تاکوگراف")
        self._gps_id = _line("۱۵ رقم", 15)
        self._gps_vendor = _line()
        self._tacho = DateField()
        self._speed_until = DateField()
        for label, widget in (
            ("شماره یکتای ردیاب", self._gps_id),
            ("شرکت تأمین‌کننده GPS", self._gps_vendor),
            ("تاریخ کالیبراسیون تاکوگراف", self._tacho),
            ("اعتبار کالیبراسیون سرعت و ساعت", self._speed_until),
        ):
            track_form.addRow(label, widget)
        host.addWidget(track)

        ops, ops_form = _box("وضعیت")
        self._status = QComboBox()
        for code, label in _STATUSES:
            self._status.addItem(label, code)
        ops_form.addRow("وضعیت عملیاتی", self._status)
        host.addWidget(ops)

        self._tank, tank_form = _box("مخزن")
        self._tank_type = QComboBox()
        self._tank_type.addItems(list(_TANK_TYPES))
        self._nominal_l = _line()
        self._exact_l = _line("مثلاً ۳۰۰۰۰ تا ۳۷۵۰۰")
        self._mawp = _line("bar")
        self._test_cert = _line("شماره یا تاریخ گواهی تست")
        self._valve = _line("برند و نوع، مثلاً Fort Vale")
        self._inner_insp = DateField()
        self._pressure_test = DateField()
        self._standard_cert = _line()
        for label, widget in (
            ("نوع تانکر", self._tank_type),
            ("ظرفیت اسمی (لیتر)", self._nominal_l),
            ("حجم دقیق (لیتر)", self._exact_l),
            ("حداکثر فشار مجاز (bar)", self._mawp),
            ("گواهی تست مخزن", self._test_cert),
            ("نوع شیر تخلیه", self._valve),
            ("بازرسی داخلی مخزن", self._inner_insp),
            ("آخرین تست فشار", self._pressure_test),
            ("گواهی استاندارد تانکر", self._standard_cert),
        ):
            tank_form.addRow(label, widget)
        self._tank.setVisible(False)
        host.addWidget(self._tank)

        hint = QLabel("تاریخ‌ها با ارقام لاتین و / ذخیره می‌شوند. فیلدهای تازه هنوز ستون جدا ندارند.")
        hint.setWordWrap(True)
        host.addWidget(hint)
        scroll.setWidget(body)
        root.addWidget(scroll, 1)

        buttons = QDialogButtonBox()
        save = QPushButton("ذخیره")
        cancel = QPushButton("انصراف")
        save.setMinimumHeight(34)
        cancel.setMinimumHeight(34)
        save.clicked.connect(self._submit)
        cancel.clicked.connect(self.reject)
        buttons.addButton(save, QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(cancel, QDialogButtonBox.ButtonRole.RejectRole)
        root.addWidget(buttons)

        if record:
            self._load(record)
        self._sync_tank()
        self._refresh_plate()

    def _refresh_plate(self) -> None:
        raw = _latin_digits(self._plate_digits.text()).replace(" ", "")
        letter = self._plate_letter.currentText()
        letter = "" if letter == "حرف" else letter
        series = number = province = ""
        if "-" in raw:
            left, province = raw.split("-", 1)
            province = province[:2]
            if left.isdigit():
                series, number = left[:2], left[2:5]
        elif raw.isdigit():
            series, number = raw[:2], raw[2:5]
        self._plate_view.set_parts(series, letter, number, province)

    def _sync_tank(self) -> None:
        self._tank.setVisible(_is_tank(self._equipment.currentText()))

    def _load(self, record: dict) -> None:
        extra = record.get("extra") if isinstance(record.get("extra"), dict) else {}
        self._code.setText(str(extra.get("vehicle_code") or ""))
        index = self._equipment.findData(str(record.get("equipment_type_id") or ""))
        if index >= 0:
            self._equipment.setCurrentIndex(index)
        digits, letter = parse_national_plate(str(record.get("plate_number") or ""))
        self._plate_digits.setText(digits)
        index = self._plate_letter.findText(letter)
        self._plate_letter.setCurrentIndex(index if index >= 0 else 0)
        self._refresh_plate()
        self._set_combo(self._plate_kind, extra.get("plate_kind"))
        self._transit_tractor.setText(str(record.get("transit_plate_tractor") or ""))
        self._transit_trailer.setText(str(record.get("transit_plate_trailer") or ""))
        self._vehicle_kind.setText(str(extra.get("vehicle_kind") or record.get("vehicle_type") or ""))
        self._brand.setText(str(record.get("brand") or ""))
        self._model.setText(str(extra.get("model_name") or ""))
        self._year.setText("" if record.get("model_year") is None else str(record.get("model_year")))
        self._vin.setText(str(record.get("vin") or ""))
        self._engine.setText(str(extra.get("engine_number") or ""))
        self._capacity.setText(_text(record.get("capacity_tons")))
        self._volume.setText(str(extra.get("volume_capacity") or ""))
        self._tare.setText(_text(record.get("tare_weight_kg")))
        self._gross.setText(_text(record.get("gross_weight_kg")))
        self._axles.setText(_text(record.get("axle_count")))
        self._trailer_maker.setText(str(extra.get("trailer_maker") or ""))
        self._trailer_type.setText(str(extra.get("trailer_type") or ""))
        self._trailer_size.setText(str(extra.get("trailer_size") or ""))
        self._set_combo(self._own_status, extra.get("ownership_status"))
        self._set_combo(self._own_kind, extra.get("ownership_kind"))
        self._owner_name.setText(str(extra.get("owner_name") or ""))
        self._owner_code.setText(str(extra.get("owner_code") or ""))
        self._driver_name.setText(str(extra.get("driver_name") or ""))
        self._driver_code.setText(str(extra.get("driver_code") or ""))
        self._set_date(self._third_party, extra.get("third_party_until"))
        self._set_date(self._liability, extra.get("liability_until"))
        self._set_date(self._body_until, extra.get("body_until"))
        self._set_date(self._inspection, extra.get("inspection_until"))
        self._set_combo(self._tech, extra.get("technical_status"))
        self._repairs.setPlainText(str(extra.get("repair_notes") or ""))
        self._carnets.setText(str(extra.get("carnet_no") or ""))
        self._set_date(self._title_until, extra.get("title_until"))
        self._set_date(self._health_until, extra.get("health_book_until"))
        self._set_date(self._smart_until, extra.get("smart_card_until"))
        self._set_date(self._cemt_until, extra.get("cemt_until"))
        self._set_combo(self._photo, extra.get("photo_status"))
        self._gps_id.setText(str(extra.get("gps_id") or ""))
        self._gps_vendor.setText(str(extra.get("gps_vendor") or ""))
        self._set_date(self._tacho, extra.get("tacho_calibrated_on"))
        self._set_date(self._speed_until, extra.get("speed_cal_until"))
        status_index = self._status.findData(str(record.get("status") or "AVAILABLE"))
        if status_index >= 0:
            self._status.setCurrentIndex(status_index)
        self._set_combo(self._tank_type, extra.get("tank_type"))
        self._nominal_l.setText(str(extra.get("nominal_liters") or ""))
        self._exact_l.setText(str(extra.get("exact_liters") or ""))
        self._mawp.setText(str(extra.get("mawp_bar") or ""))
        self._test_cert.setText(str(extra.get("tank_test_cert") or ""))
        self._valve.setText(str(extra.get("valve_model") or ""))
        self._set_date(self._inner_insp, extra.get("inner_inspection_on"))
        self._set_date(self._pressure_test, extra.get("pressure_test_on"))
        self._standard_cert.setText(str(extra.get("tank_standard_cert") or ""))

    @staticmethod
    def _set_combo(widget: QComboBox, value: object) -> None:
        index = widget.findText("" if value is None else str(value))
        if index >= 0:
            widget.setCurrentIndex(index)

    @staticmethod
    def _set_date(widget: DateField, value: object) -> None:
        widget.setText("" if value is None else str(value))

    def _submit(self) -> None:
        try:
            payload = self._payload()
        except ValueError as exc:
            QMessageBox.warning(self, "ناوگان", str(exc))
            return
        self.vehicle_submitted.emit(payload)
        self.accept()

    def _payload(self) -> dict:
        letter = self._plate_letter.currentText()
        plate = compose_national_plate(self._plate_digits.text(), "" if letter == "حرف" else letter)
        vehicle_type = self._vehicle_kind.text().strip()
        if not vehicle_type:
            raise ValueError("نوع خودرو الزامی است.")
        vin = self._vin.text().strip().upper()
        if vin and len(vin) != 17:
            raise ValueError("VIN باید ۱۷ نویسه باشد یا خالی بماند.")
        gps = self._gps_id.text().strip()
        if gps and (len(gps) != 15 or not gps.isdigit()):
            raise ValueError("شماره ردیاب باید ۱۵ رقم باشد یا خالی بماند.")
        extra = {
            "vehicle_code": self._code.text().strip() or None,
            "plate_kind": self._plate_kind.currentText() or None,
            "vehicle_kind": self._vehicle_kind.text().strip() or None,
            "model_name": self._model.text().strip() or None,
            "engine_number": self._engine.text().strip() or None,
            "volume_capacity": self._volume.text().strip() or None,
            "trailer_maker": self._trailer_maker.text().strip() or None,
            "trailer_type": self._trailer_type.text().strip() or None,
            "trailer_size": self._trailer_size.text().strip() or None,
            "ownership_status": self._own_status.currentText() or None,
            "ownership_kind": self._own_kind.currentText() or None,
            "owner_name": self._owner_name.text().strip() or None,
            "owner_code": self._owner_code.text().strip() or None,
            "driver_name": self._driver_name.text().strip() or None,
            "driver_code": self._driver_code.text().strip() or None,
            "third_party_until": self._third_party.text() or None,
            "liability_until": self._liability.text() or None,
            "body_until": self._body_until.text() or None,
            "inspection_until": self._inspection.text() or None,
            "technical_status": self._tech.currentText() or None,
            "repair_notes": self._repairs.toPlainText().strip() or None,
            "carnet_no": self._carnets.text().strip() or None,
            "title_until": self._title_until.text() or None,
            "health_book_until": self._health_until.text() or None,
            "smart_card_until": self._smart_until.text() or None,
            "cemt_until": self._cemt_until.text() or None,
            "photo_status": self._photo.currentText() or None,
            "gps_id": gps or None,
            "gps_vendor": self._gps_vendor.text().strip() or None,
            "tacho_calibrated_on": self._tacho.text() or None,
            "speed_cal_until": self._speed_until.text() or None,
            "tank_type": self._tank_type.currentText() or None,
            "nominal_liters": self._nominal_l.text().strip() or None,
            "exact_liters": self._exact_l.text().strip() or None,
            "mawp_bar": self._mawp.text().strip() or None,
            "tank_test_cert": self._test_cert.text().strip() or None,
            "valve_model": self._valve.text().strip() or None,
            "inner_inspection_on": self._inner_insp.text() or None,
            "pressure_test_on": self._pressure_test.text() or None,
            "tank_standard_cert": self._standard_cert.text().strip() or None,
        }
        return {
            "id": self._record_id,
            "plate_number": plate,
            "vehicle_type": vehicle_type,
            "transit_plate_tractor": self._transit_tractor.text().strip() or None,
            "transit_plate_trailer": self._transit_trailer.text().strip() or None,
            "equipment_type_id": self._equipment.currentData() or None,
            "brand": self._brand.text().strip() or None,
            "model_year": _optional_int(self._year.text(), "سال ساخت"),
            "vin": vin or None,
            "capacity_tons": _optional_int(self._capacity.text(), "ظرفیت وزنی"),
            "tare_weight_kg": _optional_int(self._tare.text(), "وزن خالی"),
            "gross_weight_kg": _optional_int(self._gross.text(), "وزن ناخالص"),
            "axle_count": _optional_int(self._axles.text(), "تعداد محور"),
            "status": self._status.currentData(),
            "extra": extra,
        }


def _text(value: object) -> str:
    return "" if value is None else str(value)
