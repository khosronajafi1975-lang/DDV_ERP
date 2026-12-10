"""انتخاب‌گر تاریخ واحد برنامه.

هر پنل فقط همین کلاس را می‌سازد:

    from src.presentation.widgets.date_picker import DateField

    hired = DateField()
    hired.text()          # متن همان تقویمی که کاربر انتخاب کرده: 1405/09/10 یا 2026/12/01
    hired.jalali()
    hired.gregorian()
    hired.changed.connect(...)

مقدار ذخیره‌شده رقم لاتین و جداکنندهٔ / است تا با رشته‌های فعلی فرم‌ها یکی بماند.
"""
from __future__ import annotations

import datetime as _dt

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QSizePolicy, QToolButton, QVBoxLayout, QWidget,
)

_JALALI = "jalali"
_GREGORIAN = "gregorian"
_WEEKDAYS = ("ش", "ی", "د", "س", "چ", "پ", "ج")
_JALALI_MONTHS = (
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
)
_GREGORIAN_MONTHS = (
    "ژانویه", "فوریه", "مارس", "آوریل", "مه", "ژوئن",
    "ژوئیه", "اوت", "سپتامبر", "اکتبر", "نوامبر", "دسامبر",
)
_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def _fa(number: int) -> str:
    return str(number).translate(_DIGITS)


def gregorian_to_jalali(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    """میلادی به شمسی. الگوریتم روزشمار استاندارد، بدون وابستگی اضافه."""
    g_d_m = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        355666 + (365 * gy) + ((gy2 + 3) // 4) - ((gy2 + 99) // 100)
        + ((gy2 + 399) // 400) + gd + g_d_m[gm - 1]
    )
    jy = -1595 + (33 * (days // 12053))
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + (days % 31)
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + ((days - 186) % 30)
    return jy, jm, jd


def jalali_to_gregorian(jy: int, jm: int, jd: int) -> tuple[int, int, int]:
    """شمسی به میلادی. معکوس همان روزشمار."""
    jy += 1595
    days = -355668 + (365 * jy) + (jy // 33) * 8 + (((jy % 33) + 3) // 4) + jd
    if jm < 7:
        days += (jm - 1) * 31
    else:
        days += (jm - 7) * 30 + 186
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        gy += 100 * ((days - 1) // 36524)
        days = (days - 1) % 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    leap = gy % 4 == 0 and (gy % 100 != 0 or gy % 400 == 0)
    month_lengths = (0, 31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    gm = 1
    while gm <= 12 and gd > month_lengths[gm]:
        gd -= month_lengths[gm]
        gm += 1
    return gy, gm, gd


def jalali_month_length(year: int, month: int) -> int:
    if month <= 6:
        return 31
    if month <= 11:
        return 30
    return 30 if year % 33 in (1, 5, 9, 13, 17, 22, 26, 30) else 29


def _parse(text: str) -> tuple[int, int, int] | None:
    raw = (text or "").strip().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
    raw = raw.replace("-", "/").replace(".", "/")
    parts = [part for part in raw.split("/") if part]
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        return None
    year, month, day = (int(part) for part in parts)
    if not (1 <= month <= 12 and 1 <= day <= 31 and 1200 <= year <= 2200):
        return None
    return year, month, day


def _format(year: int, month: int, day: int) -> str:
    return f"{year:04d}/{month:02d}/{day:02d}"


def today_parts(calendar: str) -> tuple[int, int, int]:
    now = _dt.date.today()
    if calendar == _JALALI:
        return gregorian_to_jalali(now.year, now.month, now.day)
    return now.year, now.month, now.day


class _CalendarPopup(QFrame):
    """جدول ماه. فقط از DateField ساخته می‌شود."""

    picked = Signal(int, int, int)

    def __init__(self, calendar: str, year: int, month: int, day: int, parent: QWidget | None = None) -> None:
        super().__init__(parent, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setObjectName("unifiedDatePopup")
        self._calendar = calendar if calendar in (_JALALI, _GREGORIAN) else _JALALI
        self._year = year
        self._month = month
        self._day = day
        self.setStyleSheet(
            "#unifiedDatePopup { background:#ffffff; border:1px solid #e2e8f0; border-radius:14px; }"
            "QPushButton { border:none; background:transparent; border-radius:8px; min-height:32px; }"
            "QPushButton:hover { background:#f1f5f9; }"
            "QToolButton { border:1px solid transparent; background:#f8fafc; color:#0f172a; "
            "border-radius:999px; padding:6px 14px; font-weight:600; }"
            "QToolButton:checked { background:#0f172a; color:#ffffff; }"
            "QToolButton:hover { border-color:#cbd5e1; }"
        )
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        switch = QHBoxLayout()
        switch.setSpacing(6)
        self._modes = QButtonGroup(self)
        self._modes.setExclusive(True)
        self._jalali_button = QToolButton()
        self._jalali_button.setText("شمسی")
        self._gregorian_button = QToolButton()
        self._gregorian_button.setText("میلادی")
        for button in (self._jalali_button, self._gregorian_button):
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            self._modes.addButton(button)
            switch.addWidget(button)
        self._jalali_button.setChecked(self._calendar == _JALALI)
        self._gregorian_button.setChecked(self._calendar == _GREGORIAN)
        self._jalali_button.clicked.connect(lambda: self._set_calendar(_JALALI))
        self._gregorian_button.clicked.connect(lambda: self._set_calendar(_GREGORIAN))
        root.addLayout(switch)

        header = QHBoxLayout()
        self._prev_year = self._nav("«")
        self._prev_month = self._nav("‹")
        self._title = QLabel()
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title.setStyleSheet("color:#0f172a; font-weight:700; font-size:14px;")
        self._next_month = self._nav("›")
        self._next_year = self._nav("»")
        self._prev_year.clicked.connect(lambda: self._shift_year(-1))
        self._next_year.clicked.connect(lambda: self._shift_year(1))
        self._prev_month.clicked.connect(lambda: self._shift_month(-1))
        self._next_month.clicked.connect(lambda: self._shift_month(1))
        for widget in (self._next_year, self._next_month, self._title, self._prev_month, self._prev_year):
            header.addWidget(widget)
        header.setStretch(2, 1)
        root.addLayout(header)

        grid_host = QWidget()
        self._grid = QGridLayout(grid_host)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setHorizontalSpacing(2)
        self._grid.setVerticalSpacing(2)
        root.addWidget(grid_host)

        today = QPushButton("تاریخ روز")
        today.setCursor(Qt.CursorShape.PointingHandCursor)
        today.setStyleSheet(
            "QPushButton { background:#0ea5e9; color:#ffffff; border-radius:8px; "
            "padding:8px 12px; font-weight:700; }"
            "QPushButton:hover { background:#0284c7; }"
        )
        today.clicked.connect(self._pick_today)
        root.addWidget(today)
        self._paint()

    def _nav(self, text: str) -> QPushButton:
        button = QPushButton(text)
        button.setFixedSize(32, 32)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setStyleSheet("QPushButton { color:#334155; font-size:16px; font-weight:700; }")
        return button

    def _set_calendar(self, calendar: str) -> None:
        if calendar == self._calendar:
            return
        if calendar == _JALALI:
            self._year, self._month, self._day = gregorian_to_jalali(self._year, self._month, self._day)
        else:
            self._year, self._month, self._day = jalali_to_gregorian(self._year, self._month, self._day)
        self._calendar = calendar
        self._jalali_button.setChecked(calendar == _JALALI)
        self._gregorian_button.setChecked(calendar == _GREGORIAN)
        self._paint()

    def _shift_month(self, step: int) -> None:
        month = self._month + step
        year = self._year
        while month < 1:
            month += 12
            year -= 1
        while month > 12:
            month -= 12
            year += 1
        self._year, self._month = year, month
        self._paint()

    def _shift_year(self, step: int) -> None:
        self._year += step
        self._paint()

    def _month_length(self) -> int:
        if self._calendar == _JALALI:
            return jalali_month_length(self._year, self._month)
        if self._month == 2:
            leap = self._year % 4 == 0 and (self._year % 100 != 0 or self._year % 400 == 0)
            return 29 if leap else 28
        return (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[self._month - 1]

    def _first_weekday(self) -> int:
        """ستون شنبه = ۰. میلادی و شمسی هر دو از شنبه چیده می‌شوند."""
        if self._calendar == _JALALI:
            gy, gm, gd = jalali_to_gregorian(self._year, self._month, 1)
        else:
            gy, gm, gd = self._year, self._month, 1
        weekday = _dt.date(gy, gm, gd).weekday()  # Monday = 0
        return (weekday + 2) % 7  # Saturday = 0

    def _paint(self) -> None:
        while self._grid.count():
            item = self._grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        names = _JALALI_MONTHS if self._calendar == _JALALI else _GREGORIAN_MONTHS
        self._title.setText(f"{names[self._month - 1]} {_fa(self._year)}")
        for column, name in enumerate(_WEEKDAYS):
            label = QLabel(name)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("color:#94a3b8; font-size:11px; font-weight:700;")
            self._grid.addWidget(label, 0, column)
        today = today_parts(self._calendar)
        start = self._first_weekday()
        length = self._month_length()
        for day in range(1, length + 1):
            slot = start + day - 1
            button = QPushButton(_fa(day))
            button.setFixedSize(36, 34)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            selected = day == self._day
            is_today = (self._year, self._month, day) == today
            if selected:
                style = "QPushButton { background:#0ea5e9; color:#ffffff; font-weight:700; border-radius:8px; }"
            elif is_today:
                style = (
                    "QPushButton { color:#0369a1; font-weight:700; border:1px solid #7dd3fc; "
                    "border-radius:8px; } QPushButton:hover { background:#e0f2fe; }"
                )
            else:
                style = "QPushButton { color:#0f172a; border-radius:8px; } QPushButton:hover { background:#f1f5f9; }"
            button.setStyleSheet(style)
            button.clicked.connect(lambda _checked=False, chosen=day: self._choose(chosen))
            self._grid.addWidget(button, 1 + slot // 7, slot % 7)
        self.adjustSize()

    def _choose(self, day: int) -> None:
        self._day = day
        self.picked.emit(self._year, self._month, day)
        self.close()

    def _pick_today(self) -> None:
        year, month, day = today_parts(self._calendar)
        self._year, self._month, self._day = year, month, day
        self.picked.emit(year, month, day)
        self.close()


class DateField(QWidget):
    """فیلد تاریخ مشترک. popup تقویم شمسی یا میلادی را از یک منبع باز می‌کند."""

    changed = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._calendar = _JALALI
        year, month, day = today_parts(_JALALI)
        self._year, self._month, self._day = year, month, day
        self._has_value = False
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self._edit = QLineEdit()
        self._edit.setPlaceholderText("انتخاب تاریخ")
        self._edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        self._edit.setReadOnly(True)
        self._edit.setStyleSheet(
            "QLineEdit { background:#ffffff; color:#0f172a; border:1px solid #cbd5e1; "
            "border-radius:8px; padding:6px 10px; }"
        )
        self._button = QPushButton("تقویم")
        self._button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._button.setStyleSheet(
            "QPushButton { background:#f8fafc; color:#0f172a; border:1px solid #cbd5e1; "
            "border-radius:8px; padding:6px 12px; font-weight:600; }"
            "QPushButton:hover { background:#e2e8f0; }"
        )
        self._button.clicked.connect(self.open_calendar)
        self._edit.mousePressEvent = self._open_from_edit  # type: ignore[method-assign]
        layout.addWidget(self._edit, 1)
        layout.addWidget(self._button)

    def calendar(self) -> str:
        return self._calendar

    def set_calendar(self, calendar: str) -> None:
        """حالت پیش‌فرض popup. مقدار فعلی به تقویم جدید تبدیل می‌شود."""
        target = calendar if calendar in (_JALALI, _GREGORIAN) else _JALALI
        if target == self._calendar or not self._has_value:
            self._calendar = target
            return
        if target == _JALALI:
            self._year, self._month, self._day = gregorian_to_jalali(self._year, self._month, self._day)
        else:
            self._year, self._month, self._day = jalali_to_gregorian(self._year, self._month, self._day)
        self._calendar = target
        self._write(emit=True)

    def text(self) -> str:
        if not self._has_value:
            return ""
        return _format(self._year, self._month, self._day)

    def jalali(self) -> str:
        if not self._has_value:
            return ""
        if self._calendar == _JALALI:
            return self.text()
        year, month, day = gregorian_to_jalali(self._year, self._month, self._day)
        return _format(year, month, day)

    def gregorian(self) -> str:
        if not self._has_value:
            return ""
        if self._calendar == _GREGORIAN:
            return self.text()
        year, month, day = jalali_to_gregorian(self._year, self._month, self._day)
        return _format(year, month, day)

    def setText(self, value: str) -> None:
        """سازگار با QLineEdit. سال ۱۳۰۰ تا ۱۴۹۹ شمسی فرض می‌شود، وگرنه میلادی."""
        parsed = _parse(value)
        if parsed is None:
            self._has_value = False
            self._edit.clear()
            return
        year, month, day = parsed
        if year < 1600:
            self._calendar = _JALALI
        else:
            self._calendar = _GREGORIAN
        self._year, self._month, self._day = year, month, day
        self._has_value = True
        self._write(emit=False)

    def set_text(self, value: str) -> None:
        self.setText(value)

    def open_calendar(self) -> None:
        if not self._has_value:
            self._year, self._month, self._day = today_parts(self._calendar)
        popup = _CalendarPopup(self._calendar, self._year, self._month, self._day, self)
        popup.picked.connect(self._on_picked)
        origin = self._button.mapToGlobal(QPoint(0, self._button.height() + 4))
        popup.move(origin)
        popup.show()

    def _open_from_edit(self, event) -> None:
        QLineEdit.mousePressEvent(self._edit, event)
        self.open_calendar()

    def _on_picked(self, year: int, month: int, day: int) -> None:
        popup = self.sender()
        if isinstance(popup, _CalendarPopup):
            self._calendar = popup._calendar
        self._year, self._month, self._day = year, month, day
        self._has_value = True
        self._write(emit=True)

    def _write(self, emit: bool) -> None:
        self._edit.setText(self.text())
        if emit:
            self.changed.emit(self.text())
