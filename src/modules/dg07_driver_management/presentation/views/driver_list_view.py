"""فهرست رانندگان روی صفحه مشترک."""
from __future__ import annotations

import zipfile
from xml.sax.saxutils import escape as xml_escape

from PySide6.QtCore import QSize, QSizeF, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QPageLayout, QPainter, QPixmap, QTextDocument
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QMenu, QMessageBox, QPushButton, QSizePolicy, QTextEdit,
    QToolButton, QVBoxLayout,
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
    "انقضای پاسپورت", "ویزاهای فعال", "نوع تجهیزات", "ناوگان", "تلفن",
    "محل سکونت", "وضعیت", "تاریخ استخدام", "پوشش", "شرکت پوشش",
]
_PAGE_TWO = [
    "ردیف", "نام و نام خانوادگی", "گواهینامه بین‌المللی", "انقضای بین‌المللی",
    "گواهینامه داخلی", "نوع داخلی", "انقضای داخلی", "مالک", "راننده",
    "مجوزها", "مجوز موردی", "نام پیوست", "فایل پیوست", "وضعیت", "توضیحات",
]


def _session() -> Session:
    return Session(get_engine())


def _column_name(index: int) -> str:
    name = ""
    while index > 0:
        index, remainder = divmod(index - 1, 26)
        name = chr(65 + remainder) + name
    return name


def _write_xlsx(path: str, headers: list[str], rows: list[list[str]]) -> None:
    """اکسل راست‌به‌چپ، با کادر سلول و عرض ستون متناسب با محتوا."""
    widths = [len(text) for text in headers]
    for row in rows:
        for index, value in enumerate(row):
            widths[index] = max(widths[index], len(str(value)))
    cols = ["<cols>"]
    for index, width in enumerate(widths, start=1):
        excel_width = min(55, max(12, width + 2))
        cols.append(
            f'<col min="{index}" max="{index}" width="{excel_width}" bestFit="1" customWidth="1"/>'
        )
    cols.append("</cols>")
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        '<sheetViews><sheetView rightToLeft="1" workbookViewId="0"/></sheetViews>',
        "".join(cols),
        "<sheetData>",
    ]
    sheet_rows = [headers, *rows]
    for row_index, row in enumerate(sheet_rows, start=1):
        lines.append(f'<row r="{row_index}">')
        style = "2" if row_index == 1 else "1"
        for column_index, value in enumerate(row, start=1):
            cell = f"{_column_name(column_index)}{row_index}"
            text = xml_escape(str(value))
            lines.append(
                f'<c r="{cell}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{text}</t></is></c>'
            )
        lines.append("</row>")
    lines.extend(["</sheetData>", "</worksheet>"])
    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="2">
<font><sz val="11"/><name val="Tahoma"/></font>
<font><b/><sz val="11"/><name val="Tahoma"/></font>
</fonts>
<fills count="2">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
</fills>
<borders count="2">
<border><left/><right/><top/><bottom/><diagonal/></border>
<border>
<left style="thin"><color rgb="FF000000"/></left>
<right style="thin"><color rgb="FF000000"/></right>
<top style="thin"><color rgb="FF000000"/></top>
<bottom style="thin"><color rgb="FF000000"/></bottom>
<diagonal/>
</border>
</borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="3">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1" applyFont="1"><alignment horizontal="center" vertical="center" readingOrder="2" wrapText="1"/></xf>
<xf numFmtId="0" fontId="1" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1" applyFont="1"><alignment horizontal="center" vertical="center" readingOrder="2" wrapText="1"/></xf>
</cellXfs>
</styleSheet>"""
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="رانندگان" sheetId="1" r:id="rId1"/></sheets>
</workbook>"""
    workbook_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as package:
        package.writestr("[Content_Types].xml", content_types)
        package.writestr("_rels/.rels", rels)
        package.writestr("xl/workbook.xml", workbook)
        package.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        package.writestr("xl/styles.xml", styles)
        package.writestr("xl/worksheets/sheet1.xml", "".join(lines))


def _boxed_table(headers: list[str], rows: list[list[str]]) -> str:
    """جدول متنی با عرض ستون متناسب با بلندترین سلول."""
    matrix = [[str(cell) for cell in headers]]
    matrix.extend([str(cell) for cell in row] for row in rows)
    widths = [1] * len(headers)
    for row in matrix:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))

    def rule(left: str, mid: str, right: str) -> str:
        return left + mid.join("─" * (width + 2) for width in widths) + right

    def paint(row: list[str]) -> str:
        cells = [f" {row[index].center(widths[index])} " for index in range(len(widths))]
        return "│" + "│".join(cells) + "│"

    lines = [rule("┌", "┬", "┐"), paint(matrix[0]), rule("├", "┼", "┤")]
    for row in matrix[1:]:
        lines.append(paint(row))
    lines.append(rule("└", "┴", "┘"))
    return "\n".join(lines)


def _html_table(title: str, headers: list[str], rows: list[list[str]]) -> str:
    widths = [len(text) for text in headers]
    for row in rows:
        for index, value in enumerate(row):
            widths[index] = max(widths[index], min(len(str(value)), 40))
    total = sum(widths) or 1
    cols = "".join(f'<col style="width:{max(4, round(width * 100 / total))}%"/>' for width in widths)
    cell = "border:1px solid #000;padding:4px;text-align:center;vertical-align:middle;"
    head = "".join(f'<th style="{cell}background:#0F2D51;color:#fff;">{xml_escape(text)}</th>' for text in headers)
    body = []
    for row in rows:
        cells = "".join(f'<td style="{cell}">{xml_escape(str(text))}</td>' for text in row)
        body.append(f"<tr>{cells}</tr>")
    return (
        "<html><head><meta charset='utf-8'></head>"
        "<body dir='rtl' style='font-family:Tahoma,sans-serif;font-size:10pt'>"
        f"<h2 style='text-align:center'>{xml_escape(title)}</h2>"
        "<table dir='rtl' style='border-collapse:collapse;width:100%;table-layout:fixed'>"
        f"<colgroup>{cols}</colgroup><thead><tr>{head}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table></body></html>"
    )


def _mark_icon(mark: str) -> QIcon:
    """آیکن کوچک سفید پشت متن دکمه."""
    pixmap = QPixmap(16, 16)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setPen(QColor("white"))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, mark)
    painter.end()
    return QIcon(pixmap)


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


def _owning_layout(anchor):
    """همان چیدمانی که خود دکمه را نگه داشته، نه چیدمان بیرونی صفحه."""
    parent = anchor.parentWidget()
    layout = parent.layout() if parent is not None else None
    if layout is None:
        return None

    def walk(candidate):
        for index in range(candidate.count()):
            item = candidate.itemAt(index)
            if item is None:
                continue
            if item.widget() is anchor:
                return candidate
            nested = item.layout()
            if nested is not None:
                found = walk(nested)
                if found is not None:
                    return found
        return None

    return walk(layout)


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
        self.portrait.setFixedSize(150, 168)
        self.portrait.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.portrait.setStyleSheet(
            "QLabel { background:#f8fafc; color:#64748b; border:1px dashed #94a3b8; border-radius:10px; }"
        )
        self.info_card = QFrame()
        self.info_card.setObjectName("driverInfoCard")
        self.info_card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.info_card.setStyleSheet(
            "QFrame#driverInfoCard { background:#f8fafc; border:1px solid #dbe3ee; border-radius:10px; }"
            "QLabel { background:transparent; border:none; }"
        )
        grid = QGridLayout(self.info_card)
        grid.setContentsMargins(12, 10, 12, 10)
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(8)
        self._info_values: dict[str, QLabel] = {}
        fields = (
            ("code", "کد راننده"), ("name", "نام و نام خانوادگی"),
            ("national", "کد ملی"), ("passport", "شماره پاسپورت"),
            ("passport_exp", "انقضای پاسپورت"), ("equipment", "نوع تجهیزات"),
            ("fleet", "اتصال به ناوگان"), ("intl", "شماره گواهینامه بین‌المللی"),
            ("intl_exp", "انقضای گواهینامه بین‌المللی"), ("license", "شماره گواهینامه داخلی"),
            ("license_type", "نوع گواهینامه داخلی"), ("license_exp", "انقضای گواهینامه داخلی"),
            ("cover", "پوشش راننده"), ("company", "شرکت پوشش‌دهنده"),
            ("owner", "مالک خودرو"), ("driver", "راننده خودرو"),
            ("permits", "مجوزها"), ("permit_note", "مجوز موردی"),
            ("phone", "موبایل"), ("home", "محل سکونت"),
            ("status", "وضعیت"), ("hired", "تاریخ استخدام"),
            ("attachment", "نام پیوست"), ("attachment_file", "فایل پیوست"),
            ("notes", "توضیحات تکمیلی"),
        )
        for index, (key, title) in enumerate(fields):
            row_i, col = divmod(index, 4)
            cell = QVBoxLayout()
            cell.setSpacing(1)
            caption = QLabel(title)
            caption.setStyleSheet("color:#64748b; font-size:11px;")
            value = QLabel("—")
            value.setWordWrap(True)
            value.setStyleSheet("color:#0f172a; font-weight:600;")
            value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            cell.addWidget(caption)
            cell.addWidget(value)
            grid.addLayout(cell, row_i, col)
            self._info_values[key] = value
        visa_cell = QVBoxLayout()
        visa_cell.setSpacing(1)
        visa_caption = QLabel("ویزاهای فعال")
        visa_caption.setStyleSheet("color:#64748b; font-size:11px;")
        visa_value = QLabel("—")
        visa_value.setWordWrap(True)
        visa_value.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        visa_value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        visa_value.setStyleSheet("color:#0f172a; font-weight:600; background:#ffffff;")
        visa_value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        visa_cell.addWidget(visa_caption)
        visa_cell.addWidget(visa_value)
        grid.addLayout(visa_cell, (len(fields) + 3) // 4, 0, 1, 4)
        self._info_values["visas"] = visa_value
        strip = QHBoxLayout()
        strip.setSpacing(12)
        strip.addWidget(self.portrait, 0)
        strip.addWidget(self.info_card, 1)
        self.page.filter_layout.insertLayout(0, strip)
        self.portrait.hide()
        self.info_card.hide()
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
        self._sheet_button = QPushButton("ستون‌های صفحه بعد")
        self._sheet_button.clicked.connect(self._toggle_sheet)
        self.filters.apply_button.clicked.connect(self.reload)
        self.filters.clear_button.clicked.connect(self._clear)
        self._paint_export_buttons()
        self._arrange_commands()
        self._bind_exports()
        self.reload()

    def _clear(self) -> None:
        self.filters.search.clear()
        self.scope.setCurrentIndex(0)
        self.filters.license_type.setCurrentIndex(0)
        self.filters.status.setCurrentIndex(0)
        self._page = 1
        self.page.table.clearSelection()
        self._show_driver(None)
        self.portrait.hide()
        self.info_card.hide()
        self.reload()

    def _paint_export_buttons(self) -> None:
        """فقط همین فهرست: رنگ و آیکن سه کلید خروجی. سایر فهرست‌ها عوض نمی‌شوند."""
        specs = (
            (self.page.excel_button, "#16A34A", "خروجی Excel", "X"),
            (self.page.pdf_button, "#3F92E0", "خروجی PDF", "P"),
            (self.page.mail_button, "#286AB2", "ارسال ایمیل", "@"),
        )
        for button, color, title, mark in specs:
            button.setText(title)
            button.setIcon(_mark_icon(mark))
            button.setIconSize(QSize(16, 16))
            button.setStyleSheet(
                "QPushButton { background:%s; color:white; border:none; "
                "border-radius:8px; padding:7px 12px; }"
                "QPushButton:hover { background:%s; }"
                "QPushButton:disabled { color:#94a3b8; border:none; }" % (color, color)
            )

    def _arrange_commands(self) -> None:
        """نوار فرمان فقط همین فهرست. دکمهٔ جدید حذف نمی‌شود."""
        page = self.page
        row = _owning_layout(page.add_button)
        if row is None:
            return
        self.tools_button = QToolButton()
        self.tools_button.setText("ابزارها")
        self.tools_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.tools_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        menu = QMenu(self.tools_button)
        menu.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        menu_items = (
            ("افزودن", page.add_button),
            ("ارسال ایمیل", page.mail_button),
            ("خروجی اکسل", page.excel_button),
            ("خروجی PDF", page.pdf_button),
            ("بروزرسانی", page.refresh_button),
            ("گزارش‌گیری", page.report_button),
            ("چاپ", page.print_button),
            ("حذف", page.delete_button),
            ("ویرایش", page.edit_button),
            ("نمایش", self.view_button),
            ("جدید", page.new_button),
        )
        for title, source in menu_items:
            action = menu.addAction(title)
            action.setEnabled(source.isEnabled())
            action.triggered.connect(source.click)
        self.tools_button.setMenu(menu)
        ordered = [source for _title, source in menu_items]
        ordered.append(self.tools_button)
        while row.count():
            row.takeAt(0)
        for button in ordered:
            row.addWidget(button)
        row.addStretch(1)
        row.addWidget(self._sheet_button)
        row.addWidget(page.back_button)
        neutral = (
            page.refresh_button, page.report_button, page.print_button,
            page.edit_button, page.new_button, self.view_button,
            page.back_button,
        )
        for button in neutral:
            button.setStyleSheet(
                "QPushButton { background:white; color:#0f172a; border:1px solid #000000; "
                "border-radius:8px; padding:7px 12px; }"
                "QPushButton:disabled { color:#94a3b8; border:1px solid #000000; }"
            )
        page.add_button.setStyleSheet(
            "QPushButton { background:#0ea5e9; color:white; border:none; "
            "border-radius:8px; padding:7px 12px; }"
            "QPushButton:disabled { color:#94a3b8; border:none; }"
        )
        page.delete_button.setStyleSheet(
            "QPushButton { background:#fff1f2; color:#be123c; border:1px solid #000000; "
            "border-radius:8px; padding:7px 12px; }"
            "QPushButton:disabled { color:#94a3b8; border:1px solid #000000; }"
        )
        self.tools_button.setStyleSheet(
            "QToolButton { background:white; color:#0f172a; border:1px solid #000000; "
            "border-radius:8px; padding:7px 12px; }"
            "QToolButton::menu-indicator { image:none; width:0; }"
        )
        sheet_font = self._sheet_button.font()
        size = sheet_font.pointSize()
        sheet_font.setPointSize(max((size if size > 0 else 10) - 1, 8))
        self._sheet_button.setFont(sheet_font)
        self._sheet_button.setStyleSheet(
            "QPushButton { background:#0F2D51; color:white; border:none; "
            "border-radius:8px; padding:4px 8px; }"
        )
        self._sheet_button.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)

    def _bind_exports(self) -> None:
        """خروجی‌های فهرست رانندگان جایگزین خروجی صفحهٔ مشترک می‌شوند."""
        for button, handler in (
            (self.page.excel_button, self._save_excel),
            (self.page.pdf_button, self._save_pdf),
            (self.page.mail_button, self._compose_mail),
        ):
            try:
                button.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            button.clicked.connect(handler)

    def _ask_scope(self, title: str) -> list[DriverModel] | None:
        """یک ردیف انتخاب‌شده، یا در غیر این صورت همهٔ راننده‌های فیلترشده."""
        if not self._all:
            QMessageBox.warning(self, title, "ردیفی برای خروجی نیست.")
            return None
        chosen = QMessageBox(self)
        chosen.setWindowTitle(title)
        chosen.setIcon(QMessageBox.Icon.Question)
        chosen.setText("خروجی کدام راننده‌ها ساخته شود؟")
        all_button = chosen.addButton("همه", QMessageBox.ButtonRole.AcceptRole)
        one_button = chosen.addButton("مورد انتخاب‌شده", QMessageBox.ButtonRole.ActionRole)
        chosen.addButton("انصراف", QMessageBox.ButtonRole.RejectRole)
        chosen.exec()
        clicked = chosen.clickedButton()
        if clicked is all_button:
            return list(self._all)
        if clicked is one_button:
            row = self._row(self.page.selected_row())
            if row is None:
                QMessageBox.warning(self, title, "هیچ ردیفی انتخاب نشده است.")
                return None
            return [row]
        return None

    def _export_matrix(self, drivers: list[DriverModel]) -> tuple[list[str], list[list[str]]]:
        headers = list(_PAGE_ONE if self._sheet == 0 else _PAGE_TWO)
        values: list[list[str]] = []
        for offset, row in enumerate(drivers, 1):
            code = row.equipment_code or ""
            permits = "، ".join(name for name, flag in (
                ("هوشمند", row.permit_smart), ("ADR", row.permit_adr),
                ("CPC", row.permit_cpc), ("IDP", row.permit_idp),
            ) if flag)
            if self._sheet == 0:
                values.append([
                    str(offset), row.driver_code or "", row.full_name or "", row.national_id or "",
                    row.passport_no or "", row.passport_expires_on or "", row.active_visas or "",
                    self._labels.get(code, code), self._plates.get(str(row.id), ""),
                    row.mobile or "", row.residence or "", row.status or "", row.hired_on or "",
                    row.coverage or "", row.coverage_company or "",
                ])
            else:
                values.append([
                    str(offset), row.full_name or "", row.intl_license_number or "",
                    row.intl_license_expires_on or "", row.license_number or "",
                    row.license_type or "", row.license_expires_on or "",
                    "بله" if row.is_owner else "", "بله" if row.is_vehicle_driver else "",
                    permits, row.permit_note or "", row.attachment_title or "",
                    row.attachment_path or "", row.status or "", row.notes or "",
                ])
        return headers, values

    def _save_excel(self) -> None:
        drivers = self._ask_scope("خروجی Excel")
        if not drivers:
            return
        path, _filter = QFileDialog.getSaveFileName(self, "ذخیره Excel", "رانندگان.xlsx", "Excel (*.xlsx)")
        if not path:
            return
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"
        headers, rows = self._export_matrix(drivers)
        try:
            _write_xlsx(path, headers, rows)
        except OSError as exc:
            QMessageBox.critical(self, "خروجی Excel", str(exc))
            return
        QMessageBox.information(self, "خروجی Excel", "فایل ذخیره شد.\n" + path)

    def _save_pdf(self) -> None:
        drivers = self._ask_scope("خروجی PDF")
        if not drivers:
            return
        path, _filter = QFileDialog.getSaveFileName(self, "ذخیره PDF", "رانندگان.pdf", "PDF (*.pdf)")
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        headers, rows = self._export_matrix(drivers)
        document = QTextDocument()
        document.setHtml(_html_table("فهرست رانندگان", headers, rows))
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(path)
        printer.setPageOrientation(QPageLayout.Orientation.Landscape)
        printer.setPageSize(QPageLayout.PageSize.A4)
        document.setPageSize(QSizeF(printer.pageRect(QPrinter.Unit.Point).size()))
        try:
            document.print_(printer)
        except Exception as exc:
            QMessageBox.critical(self, "خروجی PDF", str(exc))
            return
        QMessageBox.information(self, "خروجی PDF", "فایل ذخیره شد.\n" + path)

    def _compose_mail(self) -> None:
        drivers = self._ask_scope("ارسال ایمیل")
        if not drivers:
            return
        headers, rows = self._export_matrix(drivers)
        dialog = QDialog(self)
        dialog.setWindowTitle("ارسال ایمیل")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dialog.resize(640, 480)
        form = QFormLayout(dialog)
        address = QLineEdit()
        subject = QLineEdit("فهرست رانندگان")
        body = QTextEdit()
        body.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        body.setPlainText(_boxed_table(headers, rows))
        form.addRow("گیرنده", address)
        form.addRow("موضوع", subject)
        form.addRow("متن", body)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("ارسال")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("انصراف")
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        text = body.toPlainText()
        if len(text) > 1800:
            QMessageBox.warning(
                self, "ارسال ایمیل",
                "جدول بلند است و برخی برنامه‌های ایمیل متن را کوتاه می‌کنند.",
            )
        url = QUrl(
            "mailto:" + address.text().strip()
            + "?subject=" + QUrl.toPercentEncoding(subject.text()).data().decode()
            + "&body=" + QUrl.toPercentEncoding(text).data().decode()
        )
        if not QDesktopServices.openUrl(url):
            QMessageBox.warning(self, "ارسال ایمیل", "برنامهٔ ایمیل باز نشد.")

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
                    row.passport_no or "", row.passport_expires_on or "", row.active_visas or "",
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
                    row.attachment_path or "", row.status, row.notes or "",
                ])
        self.page.fill(values, status_column=11 if self._sheet == 0 else 13)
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
            "active_visas": row.active_visas or "",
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
        self._show_driver(self._row(self.page.selected_row()))

    def _show_driver(self, row: DriverModel | None) -> None:
        path = row.photo_path if row is not None else ""
        pixmap = QPixmap(path or "")
        if pixmap.isNull():
            self.portrait.setPixmap(QPixmap())
            self.portrait.setText("تصویر راننده")
        else:
            self.portrait.setText("")
            self.portrait.setPixmap(pixmap.scaled(
                self.portrait.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        blank = "—"
        values = {key: blank for key in self._info_values}
        if row is not None:
            code = row.equipment_code or ""
            permits = "، ".join(name for name, flag in (
                ("کارت هوشمند", row.permit_smart), ("کارت ADR", row.permit_adr),
                ("کارت CPC", row.permit_cpc), ("کارت IDP", row.permit_idp),
            ) if flag)
            values = {
                "code": row.driver_code or blank,
                "name": row.full_name or blank,
                "national": row.national_id or blank,
                "passport": row.passport_no or blank,
                "passport_exp": row.passport_expires_on or blank,
                "visas": row.active_visas or blank,
                "equipment": self._labels.get(code, code) or blank,
                "fleet": self._plates.get(str(row.id), "") or blank,
                "intl": row.intl_license_number or blank,
                "intl_exp": row.intl_license_expires_on or blank,
                "license": row.license_number or blank,
                "license_type": row.license_type or blank,
                "license_exp": row.license_expires_on or blank,
                "cover": row.coverage or blank,
                "company": row.coverage_company or blank,
                "owner": "بله" if row.is_owner else "خیر",
                "driver": "بله" if row.is_vehicle_driver else "خیر",
                "permits": permits or blank,
                "permit_note": row.permit_note or blank,
                "phone": row.mobile or blank,
                "home": row.residence or blank,
                "status": row.status or blank,
                "hired": row.hired_on or blank,
                "attachment": row.attachment_title or blank,
                "attachment_file": row.attachment_path or blank,
                "notes": row.notes or blank,
            }
        for key, value in values.items():
            self._info_values[key].setText(value)

    def _view(self) -> None:
        self._view_row(self.page.selected_row())

    def _view_row(self, index: int) -> None:
        row = self._row(index)
        if row is None:
            QMessageBox.information(self, "نمایش", "یک ردیف را انتخاب کنید.")
            return
        self._show_driver(row)
        self.portrait.show()
        self.info_card.show()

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
                row.active_visas = payload.get("active_visas") or None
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
