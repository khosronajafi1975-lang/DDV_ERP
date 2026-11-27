"""
Donya Daran Vala — A4 Letterhead Preview
-----------------------------------------
Run this file from the project root:
    python letterhead_preview.py

Required:
    pip install PySide6

Keep "letterhead.jpg" beside this Python file.
The original artwork is fitted proportionally on a white A4 page.
"""

from pathlib import Path
import sys

from PySide6.QtCore import Qt, QSizeF
from PySide6.QtGui import QPixmap, QColor, QPainter, QPageLayout, QPageSize
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFileDialog, QMessageBox, QFrame,
    QSizePolicy
)


BASE_DIR = Path(__file__).resolve().parent
LETTERHEAD_FILE = BASE_DIR / "letterhead.jpg"

NAVY = "#102F50"
NAVY_DARK = "#0A2038"
BG = "#E9EEF3"


class A4Preview(QWidget):
    """Displays the letterhead on a true A4-proportion white page."""

    def __init__(self, pixmap: QPixmap, parent=None):
        super().__init__(parent)
        self.pixmap = pixmap
        self.setMinimumSize(320, 430)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # A4 portrait aspect ratio: 210 x 297 mm
        available = self.rect().adjusted(24, 18, -24, -18)
        page_w = min(available.width(), available.height() * 210 / 297)
        page_h = page_w * 297 / 210
        page = self.rect().center()
        page_rect = (
            page.x() - page_w / 2,
            page.y() - page_h / 2,
            page_w,
            page_h,
        )

        from PySide6.QtCore import QRectF
        rect = QRectF(*page_rect)

        # Soft page shadow
        shadow = rect.translated(5, 6)
        painter.fillRect(shadow, QColor(0, 0, 0, 35))
        painter.fillRect(rect, QColor("#FFFFFF"))

        # Fit the complete original image without cropping or distortion.
        image_size = self.pixmap.size()
        scale = min(rect.width() / image_size.width(),
                    rect.height() / image_size.height())
        draw_w = image_size.width() * scale
        draw_h = image_size.height() * scale
        target = QRectF(
            rect.center().x() - draw_w / 2,
            rect.center().y() - draw_h / 2,
            draw_w,
            draw_h,
        )
        painter.drawPixmap(target, self.pixmap, self.pixmap.rect())


class LetterheadWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Donya Daran Vala | A4 Letterhead")
        self.resize(1050, 850)
        self.setMinimumSize(650, 600)

        if not LETTERHEAD_FILE.exists():
            QMessageBox.critical(
                self, "فایل سربرگ پیدا نشد",
                "فایل letterhead.jpg را در کنار letterhead_preview.py قرار دهید."
            )
            raise FileNotFoundError(LETTERHEAD_FILE)

        self.pixmap = QPixmap(str(LETTERHEAD_FILE))
        if self.pixmap.isNull():
            raise RuntimeError("تصویر سربرگ قابل خواندن نیست.")

        root = QWidget()
        root.setStyleSheet(f"background:{BG};")
        layout = QVBoxLayout(root)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(14)

        header = QHBoxLayout()
        brand = QLabel("DONYA DARAN VALA")
        brand.setStyleSheet(
            f"color:{NAVY};font-size:18px;font-weight:700;letter-spacing:1px;"
        )
        subtitle = QLabel("A4  |  LETTERHEAD PREVIEW")
        subtitle.setStyleSheet("color:#65788A;font-size:10px;")
        header.addWidget(brand)
        header.addStretch()
        header.addWidget(subtitle)
        layout.addLayout(header)

        self.preview = A4Preview(self.pixmap)
        layout.addWidget(self.preview, 1)

        actions = QHBoxLayout()
        actions.addStretch()

        self.pdf_button = QPushButton("ذخیره به صورت PDF")
        self.pdf_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pdf_button.setMinimumHeight(42)
        self.pdf_button.setStyleSheet(f"""
            QPushButton {{
                background:{NAVY}; color:white; border:0; border-radius:7px;
                padding:0 22px; font-size:13px; font-weight:600;
            }}
            QPushButton:hover {{ background:{NAVY_DARK}; }}
        """)
        self.pdf_button.clicked.connect(self.export_pdf)
        actions.addWidget(self.pdf_button)
        layout.addLayout(actions)

        self.setCentralWidget(root)

    def export_pdf(self):
        filename, _ = QFileDialog.getSaveFileName(
            self, "ذخیره سربرگ A4", "DonyaDaranVala_Letterhead.pdf",
            "PDF Files (*.pdf)"
        )
        if not filename:
            return
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(filename)
        printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        printer.setFullPage(True)

        painter = QPainter()
        if not painter.begin(printer):
            QMessageBox.critical(self, "خطا", "ساخت فایل PDF انجام نشد.")
            return

        page_rect = printer.pageRect(QPrinter.Unit.DevicePixel)
        page_w, page_h = page_rect.width(), page_rect.height()

        # White A4 sheet, with original image centered and aspect ratio preserved.
        painter.fillRect(page_rect, Qt.GlobalColor.white)
        scale = min(page_w / self.pixmap.width(), page_h / self.pixmap.height())
        draw_w = self.pixmap.width() * scale
        draw_h = self.pixmap.height() * scale
        x = (page_w - draw_w) / 2
        y = (page_h - draw_h) / 2
        from PySide6.QtCore import QRectF
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawPixmap(
            QRectF(x, y, draw_w, draw_h),
            self.pixmap,
            self.pixmap.rect()
        )
        painter.end()
        QMessageBox.information(self, "انجام شد", f"فایل PDF ذخیره شد:\n{filename}")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Donya Daran Vala Letterhead")
    window = LetterheadWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
