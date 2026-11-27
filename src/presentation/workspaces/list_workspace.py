"""صفحه فهرست مشترک. پوسته بیرونی برنامه را تکرار نمی‌کند."""
from __future__ import annotations

import base64
import zipfile
from html import escape
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from PySide6.QtCore import QEvent, QUrl, Qt, Signal
from PySide6.QtGui import QDesktopServices, QFont, QFontMetrics, QPixmap, QTextDocument
from PySide6.QtPrintSupport import QPrintDialog, QPrinter
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QStackedLayout,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from src.presentation.styles.theme import resolve_ui_font, theme


_PAGE_SIZES = ("10", "25", "50")
_HEADER_IMAGE = "driver_header.webp"


def _paint(button: QPushButton, *, fill: str | None, border: str, text: str) -> None:
    if fill:
        button.setStyleSheet(
            f"QPushButton {{ background:{fill}; color:white; border:none; "
            "border-radius:8px; padding:7px 12px; }"
            "QPushButton:disabled { background:#cbd5e1; color:#f8fafc; }"
        )
    else:
        button.setStyleSheet(
            f"QPushButton {{ background:white; color:{text}; border:1px solid {border}; "
            "border-radius:8px; padding:7px 12px; }"
            "QPushButton:disabled { color:#94a3b8; }"
        )


def _banner_image_path() -> Path | None:
    """driver_header.webp را از چند ریشهٔ ممکن پیدا می‌کند؛ نبودنش خطا نیست."""
    here = Path(__file__).resolve()
    names = (_HEADER_IMAGE, "driver_header.jpg")
    roots = [
        here.parent,
        here.parents[2] / "resources" / "images",
        here.parents[3] / "resources" / "images",
        Path.cwd() / "resources" / "images",
        Path.cwd() / "src" / "resources" / "images",
    ]
    for root in roots:
        for name in names:
            path = root / name
            if path.is_file():
                return path
    return None


# اگر فایل تصویر کنار برنامه نباشد، همین بایت‌ها نشان داده می‌شوند.
_EMBEDDED_DRIVER_JPEG = (
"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"
)


def _banner_pixmap(banner_image: str | Path | None) -> QPixmap:
    if banner_image:
        pixmap = QPixmap(str(banner_image))
        if not pixmap.isNull():
            return pixmap
    found = _banner_image_path()
    if found is not None:
        pixmap = QPixmap(str(found))
        if not pixmap.isNull():
            return pixmap
    raw = base64.b64decode(_EMBEDDED_DRIVER_JPEG)
    pixmap = QPixmap()
    pixmap.loadFromData(raw, "JPEG")
    return pixmap


def _column_name(index: int) -> str:
    name = ""
    while index > 0:
        index, remainder = divmod(index - 1, 26)
        name = chr(65 + remainder) + name
    return name


def _write_xlsx(path: str, headers: list[str], rows: list[list[str]]) -> None:
    """حداقل فایل xlsx بدون وابستگی بیرونی."""
    sheet_rows = [headers, *rows]
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        "<sheetData>",
    ]
    for row_index, row in enumerate(sheet_rows, start=1):
        lines.append(f'<row r="{row_index}">')
        for column_index, value in enumerate(row, start=1):
            cell = f"{_column_name(column_index)}{row_index}"
            text = xml_escape(str(value))
            lines.append(
                f'<c r="{cell}" t="inlineStr"><is><t xml:space="preserve">{text}</t></is></c>'
            )
        lines.append("</row>")
    lines.extend(["</sheetData>", "</worksheet>"])
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets>
</workbook>"""
    workbook_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as package:
        package.writestr("[Content_Types].xml", content_types)
        package.writestr("_rels/.rels", rels)
        package.writestr("xl/workbook.xml", workbook)
        package.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        package.writestr("xl/worksheets/sheet1.xml", "".join(lines))


class ListWorkspace(QWidget):
    add_requested = Signal()
    edit_requested = Signal(int)
    delete_requested = Signal(int)
    view_requested = Signal(int)
    refresh_requested = Signal()
    search_requested = Signal()
    cleared = Signal()
    page_changed = Signal(int)

    def __init__(
        self,
        title: str,
        subtitle: str,
        crumb: str,
        headers: list[str],
        parent=None,
        *,
        banner_image: str | Path | None = None,
        header: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        palette = theme.palette
        self._palette = palette
        self.setFont(resolve_ui_font(theme.typography.body))
        self.setStyleSheet(
            f"background:{getattr(palette, 'background', '#f4f7fb')}; color:{palette.text_primary};"
        )
        self._headers = headers
        self._title = title
        self._page = 1
        self._pages = 1
        self._fitting = False

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(10)
        root.addWidget(
            header if header is not None else self._build_banner(title, subtitle, crumb, banner_image)
        )

        self.filter_host = QFrame()
        self.filter_host.setStyleSheet(
            f"QFrame {{ background:white; border:1px solid {palette.border}; border-radius:12px; }}"
        )
        self.filter_layout = QVBoxLayout(self.filter_host)
        self.filter_layout.setContentsMargins(10, 8, 10, 8)
        root.addWidget(self.filter_host)

        root.addLayout(self._build_commands(palette))
        root.addWidget(self._build_table(headers, palette), 1)
        root.addLayout(self._build_pager(palette))

        self.add_button.clicked.connect(self.add_requested.emit)
        self.refresh_button.clicked.connect(self.refresh_requested.emit)
        self.report_button.clicked.connect(self._save_report)
        self.mail_button.clicked.connect(self._compose_mail)
        self.excel_button.clicked.connect(self._save_excel)
        self.pdf_button.clicked.connect(self._save_pdf)
        self.print_button.clicked.connect(self._print_table)
        self.prev_button.clicked.connect(lambda: self.page_changed.emit(self._page - 1))
        self.next_button.clicked.connect(lambda: self.page_changed.emit(self._page + 1))
        self.page_size.currentIndexChanged.connect(lambda _index: self.page_changed.emit(1))
        self.edit_button.clicked.connect(self._emit_selected_edit)
        self.delete_button.clicked.connect(self._emit_selected_delete)
        self.table.doubleClicked.connect(lambda _index: self._emit_selected_edit())

    def _build_banner(
        self,
        title: str,
        subtitle: str,
        crumb: str,
        banner_image: str | Path | None,
    ) -> QFrame:
        banner = QFrame()
        banner.setObjectName("listWorkspaceBanner")
        banner.setMinimumHeight(132)
        banner.setMaximumHeight(210)
        # جهت روی خود قاب قفل می‌شود تا راننده سمت چپ و عنوان سمت راست بماند.
        banner.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        banner.setStyleSheet(
            "QFrame#listWorkspaceBanner {"
            "background:#0b4f9c; border:none; border-radius:12px; }"
            "QLabel { background:transparent; border:none; padding:0; margin:0; }"
        )

        stack = QStackedLayout(banner)
        stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
        stack.setContentsMargins(0, 0, 0, 0)

        image_label = QLabel()
        image_label.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        image_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
            | Qt.AlignmentFlag.AlignAbsolute
        )
        image_label.setScaledContents(False)
        image_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        pixmap = _banner_pixmap(banner_image)
        self._banner_source = pixmap
        self._banner_frame = banner
        self._banner_label = image_label
        stack.addWidget(image_label)

        # نقشه و عنوان داخل خود تصویرند؛ متن جدا فقط وقتی که تصویر نباشد.
        if pixmap.isNull():
            text_host = QWidget()
            text_host.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            text_host.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            text_col = QVBoxLayout(text_host)
            text_col.setContentsMargins(16, 14, 18, 14)
            text_col.setSpacing(2)
            right = (
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter
                | Qt.AlignmentFlag.AlignAbsolute
            )
            for label, font, color in (
                (QLabel(crumb), None, "#dbeafe"),
                (QLabel(title), resolve_ui_font(theme.typography.title), "white"),
                (QLabel(subtitle), None, "#dbeafe"),
            ):
                label.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
                label.setAlignment(right)
                label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
                if font is not None:
                    label.setFont(font)
                label.setStyleSheet(
                    f"color:{color}; background:transparent; border:none; padding:0; margin:0;"
                )
                text_col.addWidget(label, 0, right)
            text_col.addStretch(1)
            stack.addWidget(text_host)
            stack.setCurrentWidget(text_host)
        banner.installEventFilter(self)
        return banner

    def _build_commands(self, palette) -> QHBoxLayout:
        commands = QHBoxLayout()
        commands.setSpacing(6)
        self.back_button = QPushButton("بازگشت به منو اصلی")
        self.refresh_button = QPushButton("بروزرسانی")
        self.report_button = QPushButton("گزارش‌گیری")
        self.mail_button = QPushButton("ارسال ایمیل")
        self.excel_button = QPushButton("Excel خروجی")
        self.pdf_button = QPushButton("PDF خروجی")
        self.print_button = QPushButton("چاپ")
        self.new_button = QPushButton("جدید")
        self.delete_button = QPushButton("حذف")
        self.edit_button = QPushButton("ویرایش")
        self.add_button = QPushButton("+ افزودن")

        self.new_button.setEnabled(False)
        self.edit_button.setEnabled(True)
        self.delete_button.setEnabled(True)
        _paint(self.add_button, fill=palette.sky_500, border=palette.border, text="white")
        for button in (
            self.back_button, self.refresh_button, self.report_button, self.mail_button,
            self.excel_button, self.pdf_button, self.print_button, self.new_button, self.edit_button,
        ):
            _paint(button, fill=None, border=palette.border, text=palette.text_primary)
        self.delete_button.setStyleSheet(
            "QPushButton { background:#fff1f2; color:#be123c; "
            "border:1px solid #fecdd3; border-radius:8px; padding:7px 12px; }"
        )
        # RTL: اولین ویجت سمت راست. افزودن جای بازگشت؛ بازگشت کاملاً چپ.
        commands.addWidget(self.add_button)
        for button in (
            self.refresh_button, self.report_button, self.mail_button,
            self.excel_button, self.pdf_button, self.print_button,
            self.new_button, self.delete_button, self.edit_button,
        ):
            commands.addWidget(button)
        commands.addStretch(1)
        commands.addWidget(self.back_button)
        return commands

    def _build_table(self, headers: list[str], palette) -> QTableWidget:
        self.table = QTableWidget(0, len(headers) + 1)
        self.table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.table.setHorizontalHeaderLabels([*headers, "عملیات"])
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStretchLastSection(False)
        header.setMinimumSectionSize(28)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        header.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.table.setColumnWidth(len(headers), 96)
        self.table.viewport().installEventFilter(self)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.table.setStyleSheet(
            f"QTableWidget {{ background:white; alternate-background-color:#f8fafc; "
            f"border:1px solid {palette.border}; border-radius:12px; gridline-color:#eef2f7; }}"
            "QHeaderView::section { background:#f8fafc; color:#334155; border:none; "
            "border-bottom:1px solid #e2e8f0; padding:6px 4px; font-weight:600; }"
        )
        return self.table

    def eventFilter(self, watched, event):  # noqa: N802
        table = getattr(self, "table", None)
        if (
            table is not None
            and watched is table.viewport()
            and event.type() == QEvent.Type.Resize
        ):
            self._fit_columns()
        if watched is getattr(self, "_banner_frame", None) and event.type() == QEvent.Type.Resize:
            self._fit_banner()
        return super().eventFilter(watched, event)

    def _fit_banner(self) -> None:
        """سربرگ را به عرض صفحه می‌کشد تا راننده، نقشه و عنوان با هم دیده شوند."""
        source = getattr(self, "_banner_source", None)
        frame = getattr(self, "_banner_frame", None)
        label = getattr(self, "_banner_label", None)
        if source is None or source.isNull() or frame is None or label is None:
            return
        width = frame.width()
        if width < 40:
            return
        height = max(132, min(210, round(width * source.height() / source.width())))
        if frame.height() != height:
            frame.setFixedHeight(height)
        label.setPixmap(
            source.scaled(
                width,
                height,
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._fit_banner()
        self._fit_columns()

    def _fit_columns(self) -> None:
        """عرض هر سرستون به اندازهٔ متن خودش، و جمع ستون‌ها برابر عرض صفحه."""
        if self._fitting or not hasattr(self, "table") or self.table.columnCount() == 0:
            return
        viewport = self.table.viewport().width()
        if viewport < 80:
            return
        self._fitting = True
        try:
            header = self.table.horizontalHeader()
            base = QFont(header.font())
            pixel = base.pixelSize()
            if pixel <= 0:
                pixel = max(base.pointSize(), 11)
                base.setPixelSize(pixel)
            chosen = base
            widths = self._header_widths(base)
            for size in range(pixel, 8, -1):
                trial = QFont(base)
                trial.setPixelSize(size)
                widths = self._header_widths(trial)
                if sum(widths) <= viewport:
                    chosen = trial
                    break
            header.setFont(chosen)
            widths = self._header_widths(chosen)
            total = sum(widths)
            if total < viewport:
                extra = viewport - total
                targets = range(0, len(widths) - 1)
                count = len(widths) - 1
                if count > 0:
                    share, remainder = divmod(extra, count)
                    for index in targets:
                        widths[index] += share
                    widths[0] += remainder
            elif total > viewport:
                scale = viewport / total
                widths = [max(24, int(width * scale)) for width in widths]
                drift = viewport - sum(widths)
                widths[-1] += drift
            for index, width in enumerate(widths):
                self.table.setColumnWidth(index, width)
        finally:
            self._fitting = False

    def _header_widths(self, font: QFont) -> list[int]:
        metrics = QFontMetrics(font)
        widths: list[int] = []
        for column in range(self.table.columnCount()):
            item = self.table.horizontalHeaderItem(column)
            text = item.text() if item is not None else ""
            widths.append(metrics.horizontalAdvance(text) + 12)
        widths[-1] = max(widths[-1], 96)
        return widths

    def _sheet(self) -> tuple[list[str], list[list[str]]]:
        last = self.table.columnCount() - 1
        headers: list[str] = []
        for column in range(last):
            item = self.table.horizontalHeaderItem(column)
            headers.append(item.text() if item is not None else "")
        rows: list[list[str]] = []
        for row in range(self.table.rowCount()):
            values: list[str] = []
            for column in range(last):
                widget = self.table.cellWidget(row, column)
                if isinstance(widget, QLabel):
                    values.append(widget.text())
                    continue
                cell = self.table.item(row, column)
                values.append(cell.text() if cell is not None else "")
            rows.append(values)
        return headers, rows

    def _html_table(self) -> str:
        headers, rows = self._sheet()
        head = "".join(f"<th>{escape(text)}</th>" for text in headers)
        body = []
        for row in rows:
            cells = "".join(f"<td>{escape(text)}</td>" for text in row)
            body.append(f"<tr>{cells}</tr>")
        return (
            "<html><head><meta charset='utf-8'></head>"
            "<body dir='rtl' style='font-family:Tahoma,sans-serif'>"
            f"<h2>{escape(self._title)}</h2>"
            "<table border='1' cellspacing='0' cellpadding='4' "
            "style='border-collapse:collapse;width:100%;text-align:center'>"
            f"<thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody>"
            "</table></body></html>"
        )

    def _ask_path(self, title: str, suggested: str, file_filter: str) -> str:
        path, _selected = QFileDialog.getSaveFileName(self, title, suggested, file_filter)
        return path

    def _save_report(self) -> None:
        path = self._ask_path("محل ذخیره گزارش", f"{self._title}.html", "گزارش HTML (*.html)")
        if not path:
            return
        if not path.lower().endswith(".html"):
            path += ".html"
        Path(path).write_text(self._html_table(), encoding="utf-8")
        QMessageBox.information(self, "گزارش", "گزارش ذخیره شد.")

    def _save_excel(self) -> None:
        path = self._ask_path("محل ذخیره اکسل", f"{self._title}.xlsx", "Excel (*.xlsx)")
        if not path:
            return
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"
        headers, rows = self._sheet()
        _write_xlsx(path, headers, rows)
        QMessageBox.information(self, "خروجی اکسل", "فایل اکسل ذخیره شد.")

    def _save_pdf(self) -> None:
        path = self._ask_path("محل ذخیره PDF", f"{self._title}.pdf", "PDF (*.pdf)")
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        printer = QPrinter(QPrinter.PrinterMode.ScreenResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(path)
        document = QTextDocument()
        document.setHtml(self._html_table())
        document.print_(printer)
        QMessageBox.information(self, "خروجی PDF", "فایل PDF ذخیره شد.")

    def _print_table(self) -> None:
        printer = QPrinter(QPrinter.PrinterMode.ScreenResolution)
        dialog = QPrintDialog(printer, self)
        dialog.setWindowTitle("چاپ")
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        document = QTextDocument()
        document.setHtml(self._html_table())
        document.print_(printer)

    def _compose_mail(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("ارسال ایمیل")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dialog.setMinimumWidth(460)
        form = QFormLayout(dialog)
        sender = QLineEdit()
        sender.setPlaceholderText("فرستنده")
        recipient = QLineEdit()
        recipient.setPlaceholderText("گیرنده")
        subject = QLineEdit(self._title)
        preview = QTextEdit()
        preview.setReadOnly(True)
        preview.setPlainText(self._plain_table())
        preview.setMinimumHeight(160)
        form.addRow("فرستنده", sender)
        form.addRow("گیرنده", recipient)
        form.addRow("موضوع", subject)
        form.addRow("متن", preview)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("ارسال")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("انصراف")
        form.addRow(buttons)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        mail_from = sender.text().strip()
        mail_to = recipient.text().strip()
        if "@" not in mail_from or "@" not in mail_to:
            QMessageBox.warning(self, "ایمیل", "آدرس فرستنده و گیرنده را کامل وارد کنید.")
            return
        url = QUrl(
            "mailto:" + mail_to
            + "?subject=" + QUrl.toPercentEncoding(subject.text().strip()).data().decode()
            + "&body=" + QUrl.toPercentEncoding(
                f"از: {mail_from}\n\n" + preview.toPlainText()
            ).data().decode()
        )
        if not QDesktopServices.openUrl(url):
            QMessageBox.warning(self, "ایمیل", "برنامهٔ ایمیل سیستم باز نشد.")

    def _plain_table(self) -> str:
        headers, rows = self._sheet()
        lines = ["\t".join(headers)]
        lines.extend("\t".join(row) for row in rows)
        return "\n".join(lines)

    def _build_pager(self, palette) -> QHBoxLayout:
        pager = QHBoxLayout()
        self.count_label = QLabel("نمایش ۰ تا ۰ از ۰ رکورد")
        self.page_size = QComboBox()
        self.page_size.addItems(_PAGE_SIZES)
        self.prev_button = QPushButton("قبلی")
        self.next_button = QPushButton("بعدی")
        self.page_label = QLabel("صفحه ۱ از ۱")
        for button in (self.prev_button, self.next_button):
            _paint(button, fill=None, border=palette.border, text=palette.text_primary)
        pager.addWidget(self.count_label)
        pager.addStretch(1)
        pager.addWidget(QLabel("تعداد در صفحه"))
        pager.addWidget(self.page_size)
        pager.addWidget(self.prev_button)
        pager.addWidget(self.page_label)
        pager.addWidget(self.next_button)
        return pager

    def page_size_value(self) -> int:
        return int(self.page_size.currentText())

    def set_page(self, page: int, pages: int, start: int, end: int, total: int) -> None:
        self._page = page
        self._pages = max(pages, 1)
        self.page_label.setText(f"صفحه {page} از {self._pages}")
        self.count_label.setText(f"نمایش {start} تا {end} از {total} رکورد")
        self.prev_button.setEnabled(page > 1)
        self.next_button.setEnabled(page < self._pages)

    def selected_row(self) -> int:
        return self.table.currentRow()

    def _emit_selected_edit(self) -> None:
        row = self.selected_row()
        if row < 0:
            QMessageBox.information(self, "ویرایش", "یک ردیف را انتخاب کنید.")
            return
        self.edit_requested.emit(row)

    def _emit_selected_delete(self) -> None:
        row = self.selected_row()
        if row < 0:
            QMessageBox.information(self, "حذف", "یک ردیف را انتخاب کنید.")
            return
        self.delete_requested.emit(row)

    def fill(self, rows: list[list[str]], status_column: int | None = None) -> None:
        ops = self.table.columnCount() - 1
        self.table.setRowCount(len(rows))
        for index, values in enumerate(rows):
            for column, value in enumerate(values):
                if status_column is not None and column == status_column:
                    self.table.setCellWidget(index, column, self._badge(value))
                    continue
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(index, column, item)
            self.table.setCellWidget(index, ops, self._row_actions(index))
        self.table.resizeRowsToContents()
        self._fit_columns()

    def _row_actions(self, index: int) -> QWidget:
        box = QWidget()
        layout = QHBoxLayout(box)
        layout.setContentsMargins(2, 0, 2, 0)
        layout.setSpacing(2)
        view = QToolButton()
        view.setText("◉")
        view.setToolTip("مشاهده")
        edit = QToolButton()
        edit.setText("✎")
        edit.setToolTip("ویرایش")
        delete = QToolButton()
        delete.setText("✕")
        delete.setToolTip("حذف")
        for button in (view, edit, delete):
            button.setAutoRaise(True)
            button.setEnabled(True)
            button.setFixedSize(26, 26)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        view.clicked.connect(lambda _checked=False, row=index: self.view_requested.emit(row))
        edit.clicked.connect(lambda _checked=False, row=index: self.edit_requested.emit(row))
        delete.clicked.connect(lambda _checked=False, row=index: self.delete_requested.emit(row))
        layout.addWidget(view)
        layout.addWidget(edit)
        layout.addWidget(delete)
        return box

    @staticmethod
    def _badge(value: str) -> QLabel:
        colors = {
            "فعال": ("#dcfce7", "#166534"),
            "در حال بررسی": ("#fef3c7", "#92400e"),
            "غیرفعال": ("#f1f5f9", "#475569"),
        }
        bg, fg = colors.get(value, ("#e2e8f0", "#334155"))
        label = QLabel(value)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet(
            f"background:{bg}; color:{fg}; border-radius:9px; padding:2px 8px;"
        )
        return label


class FilterBar:
    """فیلترهای ساده داخل filter_host صفحه."""

    def __init__(self, host_layout: QVBoxLayout) -> None:
        row = QHBoxLayout()
        row.setSpacing(8)
        self.search = QLineEdit()
        self.license_type = QComboBox()
        self.license_type.addItems(["نوع گواهینامه", "سنگین", "سبک"])
        self.status = QComboBox()
        self.status.addItems(["وضعیت", "فعال", "در حال بررسی", "غیرفعال"])
        self.apply_button = QPushButton("جستجو")
        self.clear_button = QPushButton("پاک کردن")
        palette = theme.palette
        _paint(self.apply_button, fill=palette.sky_500, border=palette.border, text="white")
        _paint(self.clear_button, fill=None, border=palette.border, text=palette.text_primary)
        self.search.setPlaceholderText("جستجوی نام، کد ملی، شماره گواهینامه...")
        self.search.setClearButtonEnabled(True)
        self.search.setMinimumHeight(34)
        # RTL: فیلد جستجو راست، پاک‌کردن چپ (همان چیدمان تصویر).
        row.addWidget(self.search, 1)
        row.addWidget(self.license_type)
        row.addWidget(self.status)
        row.addWidget(self.apply_button)
        row.addWidget(self.clear_button)
        host_layout.addLayout(row)
