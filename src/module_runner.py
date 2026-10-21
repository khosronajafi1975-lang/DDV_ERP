"""اجرای مستقل یک ماژول DG (بدون پنجرهٔ اصلی).

پیش از این، ۲۲ اسکریپت ریشه (``run_dg01.py`` ... ``run_dg21.py`` و
``run_dg02_standalone.py``) وجود داشت که تقریباً یکسان بودند، مسیر ``sys.path``
را از CWD می‌ساختند (نه از ``__file__``) و در سه شکل مختلف نوشته شده بودند.
اکنون یک راه‌انداز واحد و پارامتریک جایگزین همهٔ آن‌ها شده است.

نمونه
-----
    python run_dg.py DG16
    python -m src.module_runner DG01
"""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QWidget

from src.presentation.module_registry import MODULE_BY_CODE, ModuleEntry, load_view_class
from src.presentation.styles import resolve_ui_font

logger = logging.getLogger("DDV_ERP.ModuleRunner")

__all__ = ["available_codes", "build_view", "main"]


def available_codes() -> list[str]:
    """فهرست کدهای معتبر ماژول."""
    return sorted(MODULE_BY_CODE)


def build_view(entry: ModuleEntry) -> QWidget:
    """ساخت نمونهٔ ویو متناظر با یک مدخل رجیستری."""
    view_class = load_view_class(entry)
    return view_class()


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="run_dg",
        description="اجرای مستقل یکی از ماژول‌های DG سامانهٔ D.D.Vala ERP.",
    )
    parser.add_argument(
        "code",
        nargs="?",
        default=None,
        help="کد ماژول، مثلاً DG01 یا DG16. برای فهرست کامل: --list",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="نمایش فهرست ماژول‌های در دسترس و خروج.",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)
    if not args.list and not args.code:
        parser.error("کد ماژول الزامی است (یا از --list برای فهرست کامل استفاده کنید).")
    return args


def main(argv: Sequence[str] | None = None) -> int:
    """نقطهٔ ورود راه‌انداز ماژول."""
    args = _parse_args(argv)

    if args.list:
        for code in available_codes():
            listed = MODULE_BY_CODE[code]
            print(f"{code}  {listed.title}")
        return 0

    code = args.code.upper()
    entry = MODULE_BY_CODE.get(code)
    if entry is None:
        print(f"خطا: کد ماژول «{args.code}» معتبر نیست.", file=sys.stderr)
        print(f"ماژول‌های در دسترس: {', '.join(available_codes())}", file=sys.stderr)
        return 2

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    app = QApplication(sys.argv[:1])
    app.setApplicationName("DDV ERP")
    app.setOrganizationName("D.D.Vala")
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    app.setStyle("Fusion")
    app.setFont(resolve_ui_font(10))

    try:
        view = build_view(entry)
    except Exception as exc:  # noqa: BLE001 - خطای راه‌اندازی باید صریح باشد
        logger.error("بارگذاری ماژول %s ناموفق بود: %s", code, exc, exc_info=True)
        print(f"خطا در بارگذاری ماژول {code}: {exc}", file=sys.stderr)
        return 1

    view.setWindowTitle(f"DDV ERP - {code} {entry.title}")
    view.resize(1400, 900)
    view.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
